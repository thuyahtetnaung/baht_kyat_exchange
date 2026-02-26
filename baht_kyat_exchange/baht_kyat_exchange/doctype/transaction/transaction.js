frappe.ui.form.on('Transaction', {
    mmk_to_sell: function(frm) {
        calculate_total_thb(frm);
    },
    selling_rate: function(frm) {
        calculate_total_thb(frm);
    }
});

function calculate_total_thb(frm) {
    if (frm.doc.mmk_to_sell && frm.doc.selling_rate) {
        let thb = (frm.doc.mmk_to_sell / 100000) * frm.doc.selling_rate;
        frm.set_value('total_thb', thb);
    }
}