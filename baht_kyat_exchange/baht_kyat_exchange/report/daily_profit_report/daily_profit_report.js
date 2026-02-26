frappe.query_reports["Daily Profit Report"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": "စတင်မည့်ရက်",
            "fieldtype": "Date",
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1)
        },
        {
            "fieldname": "to_date",
            "label": "ကုန်ဆုံးမည့်ရက်",
            "fieldtype": "Date",
            "default": frappe.datetime.get_today()
        }
    ]
};