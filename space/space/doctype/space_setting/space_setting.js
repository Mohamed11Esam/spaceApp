// Copyright (c) 2024, Your Company and contributors
// For license information, please see license.txt

frappe.ui.form.on('Space Setting', {
    after_save: function (frm) {
        frappe.ui.toolbar.clear_cache();
    }
});
