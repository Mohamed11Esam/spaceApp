$(window).on('load', function () {
    frappe.after_ajax(function () {
        const settings = frappe.boot.space_setting;

        if (!settings) return;

        // 1. Apply Navbar Color
        if (settings.navbar_background_color) {
            $('.navbar').css('background-color', settings.navbar_background_color);
        }

        // 2. Hide Help Menu
        if (settings.hide_help_menu) {
            $('.dropdown-help').attr('style', 'display: none !important');
        }

        // 3. Change App Logo
        if (settings.application_logo) {
            $('.app-logo').attr('src', settings.application_logo);
            // Adjust size if needed
            $('.app-logo').css('max-height', '30px');
        }

        // 4. Change App Name in Title
        if (settings.space_app_name) {
            document.title = settings.space_app_name;
            $('.navbar-brand .app-logo').next().text(settings.space_app_name);
        }

        // 5. Custom Navbar Title (Optional)
        if (settings.custom_navbar_title) {
            $(`<span style="font-weight: bold; margin-left: 10px;" class="hidden-xs hidden-sm">${settings.custom_navbar_title}</span>`).insertAfter("#navbar-breadcrumbs");
        }
    });
});
