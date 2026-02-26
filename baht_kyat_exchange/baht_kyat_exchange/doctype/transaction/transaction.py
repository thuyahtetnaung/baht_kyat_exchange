import frappe
from frappe.model.document import Document

class Transaction(Document):
    def on_submit(self):
        remaining_to_deduct = self.mmk_to_sell
        total_profit = 0

        # ၁။ FIFO အရ Batch တွေ ဆွဲထုတ်မယ်
        batches = frappe.get_all(
            "MMK Batch",
            filters={"remaining_mmk": (">", 0)},
            fields=["name", "remaining_mmk", "exchange_rate"],
            order_by="date asc, creation asc"
        )

        for batch in batches:
            if remaining_to_deduct <= 0:
                break

            if batch.remaining_mmk >= remaining_to_deduct:
                deduct_amount = remaining_to_deduct
            else:
                deduct_amount = batch.remaining_mmk

            # ၂။ အမြတ်တွက်မယ်
            batch_profit = (deduct_amount / 100000) * (self.selling_rate - batch.exchange_rate)
            total_profit += batch_profit

            # ၃။ Child Table (Batch Details) ထဲမှာ မှတ်တမ်းသွင်းမယ်
            self.append("batch_details", {
                "batch": batch.name,
                "deducted_amount": deduct_amount
            })

            # ၄။ Batch ထဲက ငွေကို နှုတ်မယ်
            new_remaining = batch.remaining_mmk - deduct_amount
            frappe.db.set_value("MMK Batch", batch.name, "remaining_mmk", new_remaining)

            remaining_to_deduct -= deduct_amount

        # နောက်ဆုံးရလဒ်တွေကို Save လုပ်မယ်
        self.db_set("total_profit", total_profit)
        # Child Table ထဲက data တွေကို database ထဲ တန်းသိမ်းခိုင်းတာ
        self.save_custom_children()

    def on_cancel(self):
        # ၅။ Cancel လုပ်တဲ့အခါ Child Table ထဲက batch တွေဆီ ငွေပြန်ပေါင်းပေးမယ်
        for row in self.batch_details:
            # လက်ရှိ batch ရဲ့ ကျန်ငွေကို လှမ်းယူမယ်
            current_remaining = frappe.db.get_value("MMK Batch", row.batch, "remaining_mmk")
            
            # နှုတ်ခဲ့တဲ့ ငွေကို ပြန်ပေါင်းမယ်
            updated_remaining = current_remaining + row.deducted_amount
            
            # Database မှာ အသစ်ပြန်ပြင်မယ်
            frappe.db.set_value("MMK Batch", row.batch, "remaining_mmk", updated_remaining)
        
        frappe.msgprint("Batch လက်ကျန်ငွေများအားလုံးကို နဂိုအတိုင်း ပြန်ပေါင်းပေးလိုက်တယ်")

    def save_custom_children(self):
        # Child table ကို manual update လုပ်ဖို့ လိုအပ်တဲ့ helper function
        for row in self.batch_details:
            if not row.name: # အသစ်ဖြစ်ရင်
                row.db_insert()
            else: # ရှိပြီးသားဆိုရင်
                row.db_update()