const ThemeManager = {
    cookieName: 'theme',

    init() {
        const savedTheme = this.getCookie(this.cookieName);
        const isDark = savedTheme === 'dark';
        if (isDark) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
        this.updateButtonState(isDark);
    },

    toggle() {
        const isDark = document.documentElement.classList.toggle('dark');
        this.setCookie(this.cookieName, isDark ? 'dark' : 'light', 365);
        this.updateButtonState(isDark);
    },

    updateButtonState(isDark) {
        const toggleBtn = document.getElementById('dark-mode-toggle');
        if (toggleBtn) {
            toggleBtn.setAttribute('aria-checked', isDark);
        }
    },

    setCookie(name, value, days) {
        let expires = "";
        if (days) {
            let date = new Date();
            date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
            expires = "; expires=" + date.toUTCString();
        }
        document.cookie = name + "=" + (value || "") + expires + "; path=/; SameSite=Lax";
    },

    getCookie(name) {
        let nameEQ = name + "=";
        let ca = document.cookie.split(';');
        for (let i = 0; i < ca.length; i++) {
            let c = ca[i];
            while (c.charAt(0) === ' ') c = c.substring(1, c.length);
            if (c.indexOf(nameEQ) === 0) return c.substring(nameEQ.length, c.length);
        }
        return null;
    }
};

// Apply theme on load - script needs to run early, potentially in head
ThemeManager.init();
export default ThemeManager;
