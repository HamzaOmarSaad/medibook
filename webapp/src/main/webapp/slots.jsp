<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>

<c:if test="${empty requestScope.doctor}">
  <c:redirect url="/doctors" />
</c:if>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:set var="slotCount" value="${not empty requestScope.totalSlotCount ? requestScope.totalSlotCount : 0}" />
<c:url var="cssUrl" value="/assets/styles.css" />
<c:url var="doctorsUrl" value="/doctors" />
<c:url var="slotsActionUrl" value="/slots" />
<c:url var="clearDateUrl" value="/slots">
  <c:param name="doctor_id" value="${requestScope.doctor.doctorId}" />
</c:url>

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title><c:out value="${requestScope.doctor.name}" /> Slots | <c:out value="${clinicLabel}" /></title>
  <t:headFonts />
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <t:navbar activeNav="doctors" />

  <main class="page-shell">
    <a class="back-link" href="<c:out value='${doctorsUrl}' />">&larr; Back to Doctors</a>

    <section class="doctor-summary-card" aria-label="Doctor details">
      <div class="doctor-summary-info">
        <div class="summary-badges">
          <span class="badge badge-teal"><c:out value="${requestScope.doctor.specialty}" /></span>
          <c:if test="${not empty requestScope.doctor.room}">
            <span class="badge badge-slate tabular">Room <c:out value="${requestScope.doctor.room}" /></span>
          </c:if>
          <span class="badge badge-slate tabular"><c:out value="${requestScope.doctor.formattedFee}" /></span>
          <span class="badge badge-green tabular">
            <c:out value="${slotCount}" />
            open
            <c:choose>
              <c:when test="${slotCount == 1}">slot</c:when>
              <c:otherwise>slots</c:otherwise>
            </c:choose>
          </span>
        </div>
        <h1 class="page-title"><c:out value="${requestScope.doctor.name}" /></h1>
      </div>

      <form class="date-filter-form" method="get" action="<c:out value='${slotsActionUrl}' />">
        <input type="hidden" name="doctor_id" value="<c:out value='${requestScope.doctor.doctorId}' />">
        <div class="date-filter-field">
          <label for="slot-date-filter">Filter by date</label>
          <input class="input tabular" id="slot-date-filter" name="date" type="date" value="<c:out value='${requestScope.selectedDate}' />">
        </div>
        <button class="btn btn-secondary btn-sm" type="submit">Apply date</button>
        <c:if test="${not empty requestScope.selectedDate}">
          <a class="btn btn-ghost btn-sm" href="<c:out value='${clearDateUrl}' />">Clear</a>
        </c:if>
      </form>
    </section>

    <div id="slot-selection-banner" class="selection-dock" role="status" aria-live="polite" hidden>
      <div>
        <p class="selection-title" id="slot-selection-title">Selected slot</p>
        <p class="selection-note" id="slot-selection-note">Review your price before confirming the appointment.</p>
      </div>
      <form class="selection-actions" method="post" action="${pageContext.request.contextPath}/booking/quote" id="booking-quote-form">
        <input type="hidden" name="doctor_id" value="<c:out value='${requestScope.doctor.doctorId}' />">
        <input type="hidden" name="slot_id" id="selected-slot-id" value="">
        <button class="btn btn-primary btn-sm" type="submit" id="review-price-button" disabled>Review price</button>
        <button class="btn btn-secondary btn-sm" type="button" id="clear-slot-selection">Clear</button>
      </form>
    </div>

    <c:choose>
      <c:when test="${empty requestScope.dateGroups}">
        <div class="empty-card">
          <h2>No available slots</h2>
          <p class="page-subtitle">
            <c:choose>
              <c:when test="${empty requestScope.selectedDate}">
                This doctor currently has no open slots.
              </c:when>
              <c:otherwise>
                No open slots on <c:out value="${requestScope.selectedDate}" />.
              </c:otherwise>
            </c:choose>
          </p>
          <div style="margin-top: 1.25rem;">
            <c:choose>
              <c:when test="${not empty requestScope.selectedDate}">
                <a class="btn btn-primary" href="<c:out value='${clearDateUrl}' />">Show all dates</a>
              </c:when>
              <c:otherwise>
                <a class="btn btn-primary" href="<c:out value='${doctorsUrl}' />">Browse other doctors</a>
              </c:otherwise>
            </c:choose>
          </div>
        </div>
      </c:when>
      <c:otherwise>
        <c:forEach var="group" items="${requestScope.dateGroups}" varStatus="loop">
          <section class="slot-date-group" style="animation-delay: <c:out value='${loop.index * 45}' />ms;" aria-label="Slots on <c:out value='${group.date}' />">
            <div class="slot-date-header">
              <h2 class="slot-date-title tabular"><c:out value="${group.date}" /></h2>
              <span class="badge badge-slate tabular">
                <c:out value="${group.slotCount}" />
                <c:choose>
                  <c:when test="${group.slotCount == 1}">slot</c:when>
                  <c:otherwise>slots</c:otherwise>
                </c:choose>
              </span>
            </div>

            <table class="slot-table">
              <thead>
                <tr>
                  <th>Start Time</th>
                  <th>Slot ID</th>
                  <th>Status</th>
                  <th class="action-col">Action</th>
                </tr>
              </thead>
              <tbody>
                <c:forEach var="slot" items="${group.slots}">
                  <tr data-slot-row="<c:out value='${slot.slotId}' />">
                    <td class="slot-time tabular"><c:out value="${slot.startTime}" /></td>
                    <td class="tabular">#<c:out value="${slot.slotId}" /></td>
                    <td><span class="badge badge-green"><c:out value="${slot.status}" /></span></td>
                    <td class="action-col">
                      <button
                        class="btn btn-primary btn-sm select-slot-btn"
                        type="button"
                        aria-pressed="false"
                        data-slot-id="<c:out value='${slot.slotId}' />"
                        data-slot-date="<c:out value='${slot.slotDate}' />"
                        data-start-time="<c:out value='${slot.startTime}' />">
                        Select slot
                      </button>
                    </td>
                  </tr>
                </c:forEach>
              </tbody>
            </table>
          </section>
        </c:forEach>
      </c:otherwise>
    </c:choose>
  </main>

  <script>
    (function () {
      var banner = document.getElementById("slot-selection-banner");
      var titleEl = document.getElementById("slot-selection-title");
      var clearBtn = document.getElementById("clear-slot-selection");
      var slotInput = document.getElementById("selected-slot-id");
      var reviewButton = document.getElementById("review-price-button");
      var buttons = document.querySelectorAll(".select-slot-btn");

      function clearSelection() {
        document.querySelectorAll(".slot-row-selected").forEach(function (row) {
          row.classList.remove("slot-row-selected");
        });
        buttons.forEach(function (btn) {
          btn.textContent = "Select slot";
          btn.setAttribute("aria-pressed", "false");
        });
        if (banner) {
          banner.hidden = true;
        }
        if (slotInput) slotInput.value = "";
        if (reviewButton) reviewButton.disabled = true;
      }

      buttons.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var alreadySelected = btn.getAttribute("aria-pressed") === "true";
          clearSelection();
          if (alreadySelected) {
            return;
          }
          var slotId = btn.getAttribute("data-slot-id");
          var slotDate = btn.getAttribute("data-slot-date");
          var startTime = btn.getAttribute("data-start-time");
          var row = document.querySelector('[data-slot-row="' + slotId + '"]');
          if (row) {
            row.classList.add("slot-row-selected");
          }
          if (slotInput) slotInput.value = slotId;
          if (reviewButton) reviewButton.disabled = false;
          btn.textContent = "Selected";
          btn.setAttribute("aria-pressed", "true");
          if (titleEl && banner) {
            titleEl.textContent = "Selected Slot #" + slotId + " — " + slotDate + " at " + startTime;
            banner.hidden = false;
          }
        });
      });

      if (clearBtn) {
        clearBtn.addEventListener("click", clearSelection);
      }
    })();
  </script>
</body>
</html>
