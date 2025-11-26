# Beginner's Guide: Understanding the Code Line-by-Line

This guide is designed for someone new to Frappe. It takes the code for the **Space** app and explains exactly *what* every line does and *why* it is there.

---

## Part 1: `hooks.py` (The Control Center)

This file is the most important file in any Frappe app. It tells the main Frappe system "Hey, I exist, and I want to change these specific things."

```python
# 1. Basic App Metadata
app_name = "space"
app_title = "Space"
app_publisher = "Your Company"
app_description = "Whitelabeling for Frappe"
app_email = "support@yourcompany.com"
app_license = "MIT"
```
*   **What it does**: Defines the identity of your app.
*   **Why**: When you install the app, Frappe reads this to show it in the "Help > About" section and to manage versioning.

```python
# 2. Asset Injection
app_include_css = "/assets/space/css/space_desk.css"
app_include_js = "/assets/space/js/space_desk.js"
web_include_css = "/assets/space/css/space_web.css"
```
*   **What it does**: Tells Frappe to load your custom files on every page load.
    *   `app_include_...`: Loads files in the **Desk** (the admin interface where you log in).
    *   `web_include_...`: Loads files on the **Website** (the public-facing pages).
*   **Why**: Frappe doesn't know your CSS/JS files exist unless you list them here. This is how we inject our custom styling.

```python
# 3. Boot Session
boot_session = "space.api.boot_session"
```
*   **What it does**: Points to a Python function (`boot_session` inside `space/api.py`) that runs *every time a user logs in* or reloads the desk.
*   **Why**: We need to send our settings (like the logo URL and colors) from the database to the frontend (JavaScript) so the page can change instantly.

```python
# 4. Migrations (Cleanup)
after_migrate = "space.api.after_migrate"
```
*   **What it does**: Points to a function that runs whenever you type `bench migrate` in the terminal.
*   **Why**: Sometimes Frappe updates re-create things we want to delete (like the "Welcome to ERPNext" page). This hook ensures our cleanup script runs after every update to keep the system clean.

```python
# 5. Override Website Context
website_context = {
    "favicon": "/assets/space/images/favicon.ico",
    "splash_image": "/assets/space/images/splash.png"
}
```
*   **What it does**: Replaces the default Frappe favicon and splash image (the E logo) with your own.
*   **Why**: To brand the loading screens and browser tabs.

```python
# 6. Override Update Popup
override_whitelisted_methods = {
    "frappe.utils.change_log.show_update_popup": "space.api.ignore_update_popup"
}
```
*   **What it does**: "Hijacks" a specific function. When Frappe tries to call `show_update_popup`, it will call *our* function `ignore_update_popup` instead.
*   **Why**: We want to stop the "New Update Available" popup from annoying users.

---

## Part 2: `api.py` (The Backend Logic)

This file contains the Python functions we referenced in `hooks.py`. It runs on the server.

```python
import frappe
from frappe import _
```
*   **Explanation**: Imports the `frappe` library, which gives us access to the database (`frappe.db`), session info (`frappe.session`), and more.

```python
def boot_session(bootinfo):
    """Inject Space settings into the boot object."""
    if frappe.session.user != 'Guest':
        # Fetch the settings DocType
        bootinfo.space_setting = frappe.get_single("Space Setting")
```
*   **Line-by-line**:
    *   `def boot_session(bootinfo):`: Defines the function. `bootinfo` is a dictionary of data that Frappe is about to send to the web browser.
    *   `if frappe.session.user != 'Guest':`: We only want to run this for logged-in users, not public visitors.
    *   `bootinfo.space_setting = ...`: We are adding a new key `space_setting` to the `bootinfo` dictionary.
    *   `frappe.get_single("Space Setting")`: Fetches our configuration document from the database.
*   **Result**: Now, in the web browser, our JavaScript can access `frappe.boot.space_setting` to see what color the navbar should be.

```python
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
*   **Line-by-line**:
    *   `@frappe.whitelist()`: Allows this function to be called from the web browser (AJAX).
    *   `if not frappe.db.get_single_value(...)`: Checks our settings. "Is the 'Disable Updates' checkbox UNCHECKED?"
    *   `from frappe.utils... import ...`: If updates are NOT disabled, we import the *original* Frappe function.
    *   `return show_update_popup()`: And run it.
    *   *Implicit else*: If updates ARE disabled, the function does nothing and returns `None`, so no popup appears.

---

## Part 3: `public/js/space_desk.js` (The Frontend Logic)

This file runs in the user's web browser. It uses **jQuery** (the `$` symbol) to change the page.

```javascript
$(window).on('load', function() {
    frappe.after_ajax(function () {
        // ... code ...
    });
});
```
*   **Explanation**:
    *   `$(window).on('load', ...)`: Wait until the entire page (images, scripts) is fully loaded.
    *   `frappe.after_ajax(...)`: Wait even longer—until Frappe has finished its initial data fetching. This ensures the menu bar and icons actually exist on the screen before we try to change them.

```javascript
const settings = frappe.boot.space_setting;
if (!settings) return;
```
*   **Explanation**:
    *   `frappe.boot.space_setting`: Remember `api.py`? This is where we retrieve that data we injected.
    *   `if (!settings) return;`: Safety check. If for some reason the settings didn't load, stop here so we don't cause an error.

```javascript
// 1. Apply Navbar Color
if (settings.navbar_background_color) {
    $('.navbar').css('background-color', settings.navbar_background_color);
}
```
*   **Line-by-line**:
    *   `if (settings.navbar_background_color)`: Check if the user actually picked a color in the settings.
    *   `$('.navbar')`: Find the HTML element with the class `navbar` (the top bar).
    *   `.css('background-color', ...)`: Change its CSS background color to the value from our settings.

```javascript
// 2. Hide Help Menu
if (settings.hide_help_menu) {
    $('.dropdown-help').attr('style', 'display: none !important');
}
```
*   **Explanation**:
    *   `$('.dropdown-help')`: Find the "Help" dropdown menu.
    *   `.attr('style', 'display: none !important')`: Force it to hide. We use `!important` to override any default Frappe styles that might try to show it.

---

## Summary of the Flow

1.  **Developer** (You) writes code in `hooks.py` to connect everything.
2.  **Admin** (User) goes to "Space Setting" DocType and saves their logo and colors.
3.  **User** logs in.
4.  **Server** (`api.py`) runs `boot_session`, grabs the settings, and sends them to the browser.
5.  **Browser** (`space_desk.js`) receives the settings and paints the navbar blue (or whatever color was chosen) and hides the help menu.

This is the core loop of how a Whitelabel app works!
