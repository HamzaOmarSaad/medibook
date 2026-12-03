<%@ tag description="Accessible password input with eye visibility toggle" pageEncoding="UTF-8" %>
<%@ attribute name="id" required="true" type="java.lang.String" %>
<%@ attribute name="name" required="true" type="java.lang.String" %>
<%@ attribute name="autocomplete" required="false" type="java.lang.String" %>
<%@ attribute name="placeholder" required="false" type="java.lang.String" %>
<%@ attribute name="minlength" required="false" type="java.lang.String" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>

<div class="input-wrap">
  <input
    class="input"
    id="<c:out value='${id}' />"
    name="<c:out value='${name}' />"
    type="password"
    required
    <c:if test="${not empty minlength}">minlength="<c:out value='${minlength}' />"</c:if>
    <c:if test="${not empty autocomplete}">autocomplete="<c:out value='${autocomplete}' />"</c:if>
    <c:if test="${not empty placeholder}">placeholder="<c:out value='${placeholder}' />"</c:if>>
  <button
    class="input-toggle"
    type="button"
    data-toggle-target="<c:out value='${id}' />"
    aria-controls="<c:out value='${id}' />"
    aria-pressed="false"
    aria-label="Show password"
    title="Show password">
    <svg class="icon-eye-open" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/>
      <circle cx="12" cy="12" r="3"/>
    </svg>
    <svg class="icon-eye-closed" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/>
      <path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c6.5 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/>
      <path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3.5 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/>
      <line x1="2" y1="2" x2="22" y2="22"/>
    </svg>
  </button>
</div>
