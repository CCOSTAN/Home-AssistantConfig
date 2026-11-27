/* Viewport effects share the same holiday and takeover gate. */
(function (root) {
    'use strict';
    if (root.BearStoneHolidayPass) return;
    var pass = '', peek = '', timer = 0, expiry = 0, image = null, dialog = false;
    var motion = root.matchMedia('(prefers-reduced-motion: reduce)');
    var allowed = /^\/local\/kiosk\/holiday-popups\/[a-z0-9_-]+\.(gif|webp|apng|png)\?v=[0-9a-f]{16}$/i;
    var routes = /^\/(lovelace\/(0|home|mobile)|dashboard-infrastructure\/(0|home)|dashboard-kiosk-satellite-staging\/(0|home)|dashboard-bedroom\/(0|home))\/?$/;

    function clearImage() {
        clearTimeout(expiry);
        if (image) { image.onload = null; image.onerror = null; image.remove(); image = null; }
    }
    function run(isPeek) {
        clearImage();
        if (document.hidden || motion.matches || dialog) { suspend(); return; }
        // The pass starts at 12s, the large peek at 45s, in the 90s card-peek cycle.
        timer = setTimeout(function () { run(!isPeek); }, isPeek ? 57000 : 33000);
        var asset = isPeek ? peek : pass;
        if (!asset) return;
        var node = new Image();
        image = node;
        node.alt = '';
        node.setAttribute('aria-hidden', 'true');
        node.id = isPeek ? 'bearstone-holiday-edge-peek' : 'bearstone-holiday-pass';
        node.onload = function () {
            if (image !== node) return;
            document.body.appendChild(node);
        };
        function finish() { if (image === node) clearImage(); }
        node.onerror = finish;
        node.addEventListener('animationend', finish, {once: true});
        expiry = setTimeout(finish, 5200);
        node.src = asset;
    }
    function update(passUrl, peekUrl) {
        var enabled = !document.hidden && !motion.matches && !dialog;
        var nextPass = enabled && allowed.test(passUrl || '') ? passUrl : '';
        var nextPeek = enabled && allowed.test(peekUrl || '') ? peekUrl : '';
        if (pass === nextPass && peek === nextPeek) return;
        var wasActive = !!(pass || peek);
        pass = nextPass;
        peek = nextPeek;
        if (!pass && !peek) {
            clearTimeout(timer);
            clearImage();
        } else if (!wasActive) {
            timer = setTimeout(function () { run(false); }, 12000);
        } else if (image && image.getAttribute('src') !== (image.id === 'bearstone-holiday-edge-peek' ? peek : pass)) {
            clearImage();
        }
    }
    function lovelace() {
        var app = document.querySelector('home-assistant');
        var hass = app && app.hass;
        var art = hass && hass.states['sensor.dashboard_holiday_animation'];
        var active = routes.test(location.pathname) && hass && hass.connected !== false &&
            hass.connection && hass.connection.connected && art && allowed.test(art.state);
        update(active && art.attributes.pass_url, active && art.attributes.peek_url);
    }
    root.BearStoneHolidayPass = {update: update};
    function suspend() { update(''); }
    document.addEventListener('visibilitychange', function () { if (document.hidden) suspend(); });
    root.addEventListener('pagehide', suspend);
    if (motion.addListener) motion.addListener(function () { if (motion.matches) suspend(); });
    if (location.pathname === '/local/bedroom-kiosk.html') return;
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = '/local/kiosk/holiday-peek.css?v=3';
    document.head.appendChild(css);
    root.addEventListener('location-changed', lovelace);
    root.addEventListener('popstate', lovelace);
    root.addEventListener('dialog-opened', function () { dialog = true; suspend(); });
    root.addEventListener('dialog-closed', function () { dialog = false; lovelace(); });
    // Read the frontend's existing state subscription; no device or server polling.
    setInterval(lovelace, 500);
    lovelace();
}(window));
