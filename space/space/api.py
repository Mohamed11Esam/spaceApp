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
