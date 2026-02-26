frappe.ui.form.on('MMK Batch', {
    // initial_mmk_amount ကို ပြောင်းလဲတိုင်း တွက်မယ်
    initial_mmk_amount: function(frm) {
        calculate_equivalent_thb(frm);
    },
    // exchange_rate ကို ပြောင်းလဲတိုင်း တွက်မယ်
    exchange_rate: function(frm) {
        calculate_equivalent_thb(frm);
    }
});

function calculate_equivalent_thb(frm) {
    // ပမာဏ နဲ့ နှုန်း နှစ်ခုလုံး ရှိမှ တွက်မယ်
    if (frm.doc.initial_mmk_amount && frm.doc.exchange_rate) {
        // မြန်မာငွေ ၁ သိန်းပေါ် အခြေခံပြီး ဘတ်ငွေကို တွက်ချက်ခြင်း
        let thb = (frm.doc.initial_mmk_amount / 100000) * frm.doc.exchange_rate;
        
        // အဖြေကို Equivalent THB field ထဲ ထည့်ပေးမယ်
        frm.set_value('equivalent_thb', thb);

        // အစမှာ Remaining MMK က Initial နဲ့ တူတူပဲ ဖြစ်ရမယ်
        frm.set_value('remaining_mmk', frm.doc.initial_mmk_amount);
    }
}