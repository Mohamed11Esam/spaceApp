from . import __version__ as app_version

app_name = "space"
app_title = "Space"
app_publisher = "Your Company"
app_description = "Whitelabeling for Frappe"
app_email = "support@yourcompany.com"
app_license = "MIT"

# Assets to inject
app_include_css = "/assets/space/css/space_desk.css"
app_include_js = "/assets/space/js/space_desk.js"
web_include_css = "/assets/space/css/space_web.css"

# Boot Session (Pass settings to frontend)
boot_session = "space.api.boot_session"

# Migrations (Cleanup)
after_migrate = "space.api.after_migrate"

# Override Website Context
website_context = {
    "favicon": "/assets/space/images/favicon.ico",
    "splash_image": "/assets/space/images/splash.png"
}

# Override Update Popup
override_whitelisted_methods = {
    "frappe.utils.change_log.show_update_popup": "space.api.ignore_update_popup"
}
