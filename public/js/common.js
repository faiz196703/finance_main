frappe.ui.form.on('Payment Entry', {
    onload(frm) {
        if (frm.is_new() && !frm.doc.amended_from) {
            frm.set_value('reference_no', "");
            frm.set_value("cheque_book", "");
            frm.refresh_field("reference_no");
            frm.refresh_field('cheque_book');
        }
    },
    cheque_book: function (frm) {
        if (frm.doc.cheque_book) {
            get_chequebook_data(frm.doc.cheque_book, function (r) {
                if (r.message) {
                    let last_cheque_no = r.message.last_cheque_no;
                    let int_last_cheque_no = parseInt(last_cheque_no, 10);
                    let next = int_last_cheque_no + 1;
                    let next_cheque_no = String(next).padStart(6, '0');
                    frm.set_value('reference_no', next_cheque_no);
                    frm.refresh_field('reference_no');
                }
            });
        }
    },
    // after_save: function (frm) {
    //     if (frm.doc.cheque_book && !frm.doc.amended_from ) {
    //         get_chequebook_data(frm.doc.cheque_book, function (r) {
    //             if (r.message) {
    //                 let current_cheque_no = frm.doc.reference_no;
    //                 Promise.all([
    //                     frappe.db.get_value('Journal Entry', { cheque_no: current_cheque_no }, 'cheque_no'),
    //                     frappe.db.get_value('Payment Entry', { reference_no: current_cheque_no }, 'reference_no')
    //                 ]).then(results => {
    //                     let jvcheque = results[0]?.message?.cheque_no;
    //                     console.log(jvcheque);
    //                     let paycheque = results[1]?.message?.reference_no;
    //                     console.log(paycheque);
    //                     if (jvcheque || paycheque ) {
    //                         frappe.throw({
    //                             title: __('Invalid Cheque Number'),
    //                             message: __('The cheque number {0} is already used in another entry. Please reselect the cheque book.', [current_cheque_no]),
    //                             indicator: 'red'
    //                         });
    //                         frm.set_value('cheque_book', '');
    //                     } else {
    //                         console.log("else part .............................")
    //                         frappe.db.set_value('Cheque Book Manager', frm.doc.cheque_book, {
    //                             'last_cheque_no': current_cheque_no,
    //                             'available_cheques': r.message.available_cheques - 1
    //                         });
    //                     }
    //                 })
    //             }
    //         });
    //     }
    // }
});


var list_of_accounts = "Hello World"; // This is a global variable
frappe.ui.form.on('Journal Entry', {
    onload(frm) {
        if (frm.is_new() && !frm.doc.amended_from && frm.doc.voucher_type == "Bank Entry") {
            frm.set_value('cheque_no', "");
            frm.set_value("cheque_book", "");
            frm.refresh_field("reference_no");
            frm.refresh_field('cheque_book');
        }
    },
    voucher_type: function (frm) {
        console.log('Ok')
        frm.set_query('cheque_book', function () {
            // Get all accounts from the Accounting Entry child table
            const bank_accounts = frm.doc.accounts
                ? frm.doc.accounts.map(row => row.account)
                : [];

            if (bank_accounts.length > 0) {
                return {
                    filters: [
                        ['Cheque Book Manager', 'docstatus', '=', '1'],
                        ['Cheque Book Manager', 'available_cheques', '!=', 0],
                        ['Cheque Book Manager', 'bank_account', 'in', bank_accounts]
                    ]
                };
            } else {
                return {
                    filters: [
                        ['Cheque Book Manager', 'docstatus', '=', '1'],
                        ['Cheque Book Manager', 'available_cheques', '!=', 0]
                    ]
                };
            }
        })
    },
    cheque_book: function (frm) {
        if (frm.doc.cheque_book) {
            get_chequebook_data(frm.doc.cheque_book, function (r) {
                if (r.message) {
                    let last_cheque_no = r.message.last_cheque_no;
                    let int_last_cheque_no = parseInt(last_cheque_no, 10);
                    let next = int_last_cheque_no + 1;
                    let next_cheque_no = String(next).padStart(6, '0');
                    frm.set_value('cheque_no', next_cheque_no);
                    frm.refresh_field('cheque_no');
                }
            });
        }
    }
});

function get_chequebook_data(cheque_book, callback) {
    frappe.call({
        method: "frappe.client.get",
        args: {
            doctype: "Cheque Book Manager",
            name: cheque_book
        },
        callback: callback
    });
}

frappe.ui.form.on('Sales Invoice', {
    custom__is_exempt: function (frm) {
        console.log('custom__is_exempt triggered');
        if (frm.doc.items && frm.doc.items.length) {
            frm.doc.items.forEach(item => {
                item.is_exempt = frm.doc.custom__is_exempt ? 1 : 0;
            });
            frm.refresh_field('items');
        } else {
            console.log('No items found in the table');
        }
    },
    custom__is_zero_rated: function (frm) {
        console.log('custom__is_zero_rated triggered');
        if (frm.doc.items && frm.doc.items.length) {
            frm.doc.items.forEach(item => {
                item.is_zero_rated = frm.doc.custom__is_zero_rated ? 1 : 0;
            });
            frm.refresh_field('items');
        } else {
            console.log('No items found in the table');
        }
    }
});

frappe.ui.form.on('Purchase Invoice', {
    taxes_and_charges: function (frm) {
        calculate_recoverable_expenses(frm);
    },
    total: function (frm) {
        calculate_recoverable_expenses(frm);
    },
    validate: function (frm) {
        calculate_recoverable_expenses(frm);
    }
});

function calculate_recoverable_expenses(frm) {
    // Fetch the selected tax template details
    if (frm.doc.custom_apply_recoverable_standard_rated_expenses && frm.doc.taxes_and_charges) {
        frappe.db.get_doc('Purchase Taxes and Charges Template', frm.doc.taxes_and_charges)
            .then(template => {
                let total_tax_rate = 0;

                // Calculate the sum of all tax rates in the template
                if (template.taxes && template.taxes.length) {
                    total_tax_rate = template.taxes.reduce((sum, tax) => {
                        return sum + (tax.rate || 0);
                    }, 0);
                }

                // Multiply total tax rate with the total amount
                const recoverable_expenses = (total_tax_rate / 100) * (frm.doc.total || 0);

                // Set the calculated value in recoverable_standard_rated_expenses
                frm.set_value('recoverable_standard_rated_expenses', recoverable_expenses);

                // Refresh the field
                frm.refresh_field('recoverable_standard_rated_expenses');
            })
            .catch(err => {
                console.error('Error fetching tax template:', err);
            });
    } else {
        // Clear the recoverable_standard_rated_expenses if no template is selected
        frm.set_value('recoverable_standard_rated_expenses', 0);
        frm.refresh_field('recoverable_standard_rated_expenses');
    }
}
