document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector("[data-menu-toggle]");
  var nav = document.querySelector("[data-nav]");
  if (!toggle || !nav) return;

  toggle.addEventListener("click", function () {
    var open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });

  nav.querySelectorAll("a").forEach(function (link) {
    link.addEventListener("click", function () {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    });

    var appointmentForm = document.querySelector("[data-appointment-form]");
    if (!appointmentForm) return;

    var serviceField = appointmentForm.querySelector("#id_service");
    var staffField = appointmentForm.querySelector("#id_staff_member");
    var dateField = appointmentForm.querySelector("#id_appointment_date");
    var timeField = appointmentForm.querySelector("#id_appointment_time");
    var availability = appointmentForm.querySelector("#staff-availability");

    if (!serviceField || !staffField || !dateField || !timeField) return;

    function refreshAvailableStaff() {
      var params = new URLSearchParams({
        service: serviceField.value,
        date: dateField.value,
        time: timeField.value,
        appointment: appointmentForm.dataset.appointmentId || ""
      });
      var selectedStaff = staffField.value;

      fetch("/appointments/available-staff/?" + params.toString(), {
        headers: { "X-Requested-With": "XMLHttpRequest" }
      })
        .then(function (response) {
          if (!response.ok) throw new Error("Could not check availability");
          return response.json();
        })
        .then(function (data) {
          staffField.innerHTML = "";
          var placeholder = document.createElement("option");
          placeholder.value = "";
          placeholder.textContent = data.staff.length ? "Select an available staff member" : "No staff available";
          staffField.appendChild(placeholder);

          data.staff.forEach(function (staff) {
            var option = document.createElement("option");
            option.value = staff.id;
            option.textContent = staff.specialty ? staff.name + " - " + staff.specialty : staff.name;
            if (String(staff.id) === selectedStaff) option.selected = true;
            staffField.appendChild(option);
          });

          staffField.disabled = data.staff.length === 0;
          if (serviceField.value && dateField.value && timeField.value) {
            availability.textContent = data.staff.length
              ? data.staff.length + " staff member(s) available for this time."
              : "No staff members are available for this service and time.";
          } else {
            availability.textContent = "Choose a service, date and time to check availability.";
          }
        })
        .catch(function () {
          availability.textContent = "Availability could not be checked. Please try again.";
        });
    }

    [serviceField, dateField, timeField].forEach(function (field) {
      field.addEventListener("change", refreshAvailableStaff);
    });
    refreshAvailableStaff();
  });
});
