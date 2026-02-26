import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    
    # Summary Cards အတွက် Data တွက်ချက်ခြင်း
    report_summary = get_report_summary(data)
    
    # Chart (ဂရပ်) အတွက် Data
    chart = get_chart(data)

    return columns, data, None, chart, report_summary

def get_columns():
    return [
        {"label": "နေ့စွဲ", "fieldname": "date", "fieldtype": "Date", "width": 120},
        {"label": "ရောင်းလိုက်သည့် ကျပ်ငွေစုစုပေါင်း", "fieldname": "total_mmk", "fieldtype": "Currency", "width": 180},
        {"label": "ရရှိသည့် ဘတ်ငွေစုစုပေါင်း", "fieldname": "total_thb", "fieldtype": "Currency", "width": 180},
        {"label": "စုစုပေါင်း အမြတ် (ဘတ်)", "fieldname": "total_profit", "fieldtype": "Currency", "width": 150}
    ]

def get_data(filters):
    # Filter တွေကို အသုံးပြုပြီး Query ထုတ်မယ်
    conditions = "WHERE docstatus = 1"
    if filters.get("from_date"):
        conditions += f" AND date >= '{filters.get('from_date')}'"
    if filters.get("to_date"):
        conditions += f" AND date <= '{filters.get('to_date')}'"

    query = f"""
        SELECT 
            date, 
            SUM(mmk_to_sell) as total_mmk, 
            SUM(total_thb) as total_thb, 
            SUM(total_profit) as total_profit
        FROM `tabTransaction`
        {conditions}
        GROUP BY date
        ORDER BY date DESC
    """
    return frappe.db.sql(query, as_dict=True)

def get_report_summary(data):
    if not data:
        # data မရှိရင်တောင် Balance ကတ်ပြားကို ပြချင်လို့ query ထပ်ထုတ်မယ်
        total_mmk = 0
        total_profit = 0
    else:
        total_mmk = sum(d.get("total_mmk", 0) for d in data)
        total_profit = sum(d.get("total_profit", 0) for d in data)

    # Database ထဲကနေ ရောင်းရန်ကျန်တဲ့ ကျပ်ငွေစုစုပေါင်းကို လှမ်းတွက်မယ်
    available_balance = frappe.db.get_value(
        "MMK Batch", 
        filters={"remaining_mmk": (">", 0)}, 
        fieldname="sum(remaining_mmk)"
    ) or 0

    return [
        {
            "value": available_balance,
            "indicator": "Orange",
            "label": "လက်ရှိကျန် ကျပ်ငွေ (Balance)",
            "datatype": "Currency",
        },
        {
            "value": total_mmk,
            "indicator": "Blue",
            "label": "စုစုပေါင်း ရောင်းရငွေ (ကျပ်)",
            "datatype": "Currency",
        },
        {
            "value": total_profit,
            "indicator": "Green" if total_profit > 0 else "Red",
            "label": "စုစုပေါင်း အမြတ် (ဘတ်)",
            "datatype": "Currency",
        }
    ]

def get_chart(data):
    if not data:
        return None

    return {
        "data": {
            "labels": [d.get("date") for d in data],
            "datasets": [
                {"name": "Profit (THB)", "values": [d.get("total_profit") for d in data]}
            ],
        },
        "type": "line", # မျဉ်းကွေးဂရပ်ပုံစံ
        "colors": ["#45A29E"]
    }