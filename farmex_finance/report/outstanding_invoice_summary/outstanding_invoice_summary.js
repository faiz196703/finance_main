frappe.query_reports["Outstanding Invoice Summary"] = {
  filters: [
    {
      fieldname: "customer",
      label: "Customer",
      fieldtype: "Link",
      options: "Customer",
      reqd: 1
    },
    {
      fieldname: "from_date",
      label: "From Date",
      fieldtype: "Date",
      default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
      reqd: 1
    },
    {
      fieldname: "to_date",
      label: "To Date",
      fieldtype: "Date",
      default: frappe.datetime.get_today(),
      reqd: 1
    }
  ],

  onload: function (report) {
    report.page.add_inner_button("Print Report", function () {
      const customer = report.get_filter_value("customer");
      const from_date = report.get_filter_value("from_date");
      const to_date = report.get_filter_value("to_date");

      if (!customer || !from_date || !to_date) {
        frappe.msgprint("Please select Customer, From Date, and To Date.");
        return;
      }

      frappe.call({
        method: "farmex_finance.api.get_outstanding_print_html",
        args: {
          customer,
          from_date,
          to_date
        },
        callback: function (r) {
          if (r.message) {
            const win = window.open("", "_blank");
            win.document.write(r.message);
            win.document.close();
            win.print();
          }
        }
      });
    });
  }
};
