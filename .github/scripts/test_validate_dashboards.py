"""Protect repository dashboard and Recorder validation across checkouts."""

from pathlib import Path
import tempfile
from textwrap import dedent
import unittest

from validate_dashboards import (
    DashboardRepositoryValidator,
    ValidationError,
    recorder_filters,
    recorder_includes,
    validate_entity_references,
)


class EntityReferenceParityTests(unittest.TestCase):
    def test_runtime_registry_cannot_hide_missing_public_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            storage = root / "config" / ".storage"
            storage.mkdir(parents=True)
            (storage / "core.entity_registry").write_text(
                '{"entities": [{"entity_id": "sensor.runtime_only"}]}',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValidationError, "unknown static dashboard entity"):
                validate_entity_references(root, {"sensor.runtime_only"})

    def test_public_allowlist_supports_clean_and_runtime_checkouts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            scripts = root / ".github" / "scripts"
            scripts.mkdir(parents=True)
            (scripts / "dashboard_entity_allowlist.txt").write_text(
                "sensor.runtime_only\n", encoding="utf-8"
            )
            validate_entity_references(root, {"sensor.runtime_only"})
            storage = root / "config" / ".storage"
            storage.mkdir()
            (storage / "core.entity_registry").write_text(
                '{"entities": [{"entity_id": "sensor.runtime_only"}]}',
                encoding="utf-8",
            )
            validate_entity_references(root, {"sensor.runtime_only"})


class RecorderGraphTests(unittest.TestCase):
    def test_visible_series_needs_history_but_live_readings_do_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "config"
            config.mkdir()
            (config / "configuration.yaml").write_text(
                dedent("""\
                    recorder: !include recorder.yaml
                    lovelace:
                      resource_mode: yaml
                      resources: !include resources.yaml
                      dashboards:
                        dashboard-test: {mode: yaml, filename: dashboard.yaml}
                    """)
            )
            (config / "resources.yaml").write_text("[]")
            (config / "recorder.yaml").write_text(
                "include: {entities: sensor.ap_keep}\n"
                "exclude: {entity_globs: ['sensor.ap_*']}\n"
            )
            (config / "dashboard.yaml").write_text(
                "views: [{path: network, cards: !include cards.yaml}]"
            )
            cards = config / "cards.yaml"
            live_cards = dedent("""\
                - type: custom:mini-graph-card
                  name: Clients
                  entities:
                    - sensor.ap_keep
                    - {entity: sensor.ap_total, show_graph: false}
                    - {entity: sensor.ap_limit, fixed_value: true}
                - {type: custom:mini-graph-card, show: {graph: false}, entities: [sensor.ap_office]}
                - {type: custom:button-card, entity: sensor.ap_office}
                """)
            cards.write_text(live_cards)
            DashboardRepositoryValidator(root).validate_configuration()
            cards.write_text(
                live_cards + "- {type: custom:mini-graph-card, name: Office, entities: [sensor.ap_office]}"
            )
            with self.assertRaisesRegex(
                ValidationError, r"/dashboard-test/network \| Office \| sensor\.ap_office"
            ):
                DashboardRepositoryValidator(root).validate_configuration()

    def test_recorder_precedence_for_domain_glob_and_entity_rules(self):
        entity = "sensor.ap_office"
        cases = [
            ({}, {}, True),
            ({}, {"domains": "sensor"}, False),
            ({"entities": "sensor.other"}, {"entities": "sensor.unrelated"}, False),
            ({"entities": "sensor.other"}, {"domains": "light"}, True),
            ({"domains": "light"}, {}, False),
            ({"domains": "sensor"}, {"entity_globs": ["sensor.ap_*"]}, False),
            ({"entity_globs": ["sensor.ap_*"]}, {"domains": "sensor"}, True),
            ({"entity_globs": ["sensor.ap_*"]}, {"entities": entity}, False),
            ({"entities": entity}, {"entities": entity}, True),
        ]
        for include, exclude, expected in cases:
            with self.subTest(include=include, exclude=exclude):
                config = {"include": include, "exclude": exclude}
                included = recorder_filters(config, "include")
                excluded = recorder_filters(config, "exclude")
                self.assertEqual(recorder_includes(entity, included, excluded), expected)


if __name__ == "__main__":
    unittest.main()
