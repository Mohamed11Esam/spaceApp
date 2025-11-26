# Step-by-Step Guide: Creating the "Space" App

This guide provides every single command and line of code needed to create the **Space** app, which will whitelabel and customize your Frappe/ERPNext instance.

## Phase 1: App Initialization

Run these commands in your bench terminal:

```bash
# 1. Create the new app
bench new-app space

# 2. Install the app on your site (replace [site-name] with your actual site)
bench --site [site-name] install-app space
```

## Phase 2: Create the Configuration DocType

1.  Log in to your Frappe Desk.
2.  Search for **"DocType List"** and click **"New"**.
3.  **Name**: `Space Setting`
4.  **Module**: `Space`
5.  **Is Single**: **Yes** (Check this box!)
6.  **Fields**: Add the following fields:

| Label | Field Name | Type | Options | Mandatory |
| :--- | :--- | :--- | :--- | :--- |
| **App Name** | `space_app_name` | Data | | No |
| **Application Logo** | `application_logo` | Attach | | No |
| **Navbar Color** | `navbar_background_color` | Data | | No |
| **Navbar Title** | `custom_navbar_title` | Data | | No |
| **Hide Help Menu** | `hide_help_menu` | Check | | No |
| **Disable Updates** | `disable_updates` | Check | | No |
| **Ignore Onboard Whitelabel** | `ignore_onboard_whitelabel` | Check | | No |

7.  **Save** the DocType.

## Phase 3: Backend Code

### 1. `space/hooks.py`
Replace the entire content of `apps/space/space/hooks.py` with this:

```python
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
```

### 2. `space/api.py`
Create a new file `apps/space/space/api.py` and paste this:

```python
import frappe
from frappe import _

def boot_session(bootinfo):
    """Inject Space settings into the boot object."""
    if frappe.session.user != 'Guest':
        # Fetch the settings DocType
        bootinfo.space_setting = frappe.get_single("Space Setting")

def after_migrate():
    """Cleanup standard Frappe artifacts."""
    # 1. Remove 'Welcome to ERPNext' page
    frappe.delete_doc_if_exists('Page', 'welcome-to-erpnext', force=1)
    
    # 2. Clear 'Welcome' Blog Post
    if frappe.db.exists("Blog Post", "Welcome"):
        frappe.db.set_value("Blog Post", "Welcome", "content", "")
    
    # 3. Rename 'ERPNext User' field in Employee DocType
    frappe.db.sql("""Update `tabDocField` set label='ERP' where fieldname='erpnext_user' and parent='Employee'""")
    
    # 4. Hide Onboarding Steps (Advanced)
    if not frappe.db.get_single_value('Space Setting', 'ignore_onboard_whitelabel'):
        update_onboard_details()

def update_onboard_details():
    """Remove documentation links from onboarding modules."""
    # Update Module Onboarding
    onboard_module_details = frappe.get_all("Module Onboarding", filters={}, fields=["name"])
    for row in onboard_module_details:
        doc = frappe.get_doc("Module Onboarding", row.name)
        doc.documentation_url = ""
        doc.flags.ignore_mandatory = True
        doc.save(ignore_permissions=True)
    
    # Update Onboarding Steps
    onboard_steps_details = frappe.get_all("Onboarding Step", filters={}, fields=["name"])
    for row in onboard_steps_details:
        doc = frappe.get_doc("Onboarding Step", row.name)
        doc.intro_video_url = ""
        doc.description = ""
        doc.flags.ignore_mandatory = True
        doc.save(ignore_permissions=True)

@frappe.whitelist()
def ignore_update_popup():
    """Override the update popup logic."""
    if not frappe.db.get_single_value('Space Setting', 'disable_updates'):
        # If NOT disabled, call the original method (requires importing it)
        from frappe.utils.change_log import show_update_popup
        return show_update_popup()
```

## Phase 4: Frontend Code

### 1. `space/public/js/space_desk.js`
Create this file at `apps/space/space/public/js/space_desk.js`:

```javascript
$(window).on('load', function() {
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
```

### 2. `space/public/css/space_desk.css`
Create this file at `apps/space/space/public/css/space_desk.css`:

```css
/* Hide the help menu by default to prevent flickering */
.dropdown-help {
    display: none !important;
}

/* Custom styling for the navbar */
.navbar {
    box-shadow: 0 1px 5px rgba(0,0,0,0.1);
}
```

### 3. `space/public/css/space_web.css`
Create this file at `apps/space/space/public/css/space_web.css` for website overrides:

```css
/* Example: Hide footer attribution */
.footer-powered {
    display: none !important;
}
```

## Phase 5: Finalize and Test

1.  **Run Migrations**:
    ```bash
    bench migrate
    ```
    *This will trigger the `after_migrate` hook and clean up the welcome page.*

2.  **Clear Cache**:
    ```bash
    bench clear-cache
    ```

3.  **Configure**:
    *   Go to your Desk.
    *   Search for **"Space Setting"**.
    *   Upload a logo, set a navbar color (e.g., `#2c3e50`), and check "Hide Help Menu".
    *   Save.

4.  **Reload**: Refresh the page. You should see your new logo, color, and the help menu gone.

## Troubleshooting

*   **Changes not showing?**
    *   Run `bench clear-cache` again.
    *   Check the browser console for errors in `space_desk.js`.
    *   Ensure `hooks.py` is pointing to the correct file paths.
*   **"Space Setting" not found?**
    *   Ensure you created the DocType as "Single".
    *   Run `bench migrate` to ensure the schema is updated.
