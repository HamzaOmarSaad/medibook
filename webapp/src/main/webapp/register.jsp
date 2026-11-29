<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:url var="cssUrl" value="/assets/styles.css" />
<c:url var="registerActionUrl" value="/register" />
<c:url var="loginPageUrl" value="/login.jsp" />

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Register | <c:out value="${clinicLabel}" /></title>
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <div class="auth-page">
    <t:authAside
      headline="Create your patient profile in under a minute."
      subtitle="Your profile links your contact details and optional insurance plan so slot browsing and billing work seamlessly."
      footerNote="Passwords are hashed securely by the Patient Service">
      <li>
        <span class="step-badge">1</span>
        <div>
          <strong>Basic Health (BASIC)</strong>
          <span>50% coverage up to 200.00 EGP per consultation.</span>
        </div>
      </li>
      <li>
        <span class="step-badge">2</span>
        <div>
          <strong>Gold Care (GOLD)</strong>
          <span>80% coverage up to 500.00 EGP per consultation.</span>
        </div>
      </li>
      <li>
        <span class="step-badge">3</span>
        <div>
          <strong>University Staff (STAFF)</strong>
          <span>100% coverage up to 300.00 EGP per consultation.</span>
        </div>
      </li>
    </t:authAside>

    <main class="auth-main">
      <div class="auth-card">
        <h2 class="auth-card-title">Patient registration</h2>
        <p class="auth-card-subtitle">Enter your details to register at <c:out value="${clinicLabel}" />.</p>

        <form class="form-stack" method="post" action="<c:out value='${registerActionUrl}' />">
          <div class="form-field">
            <label for="reg-name">Full name</label>
            <input class="input" id="reg-name" name="name" type="text" required autocomplete="name" placeholder="Sara Ahmed">
          </div>

          <div class="form-field">
            <label for="reg-email">Email address</label>
            <input class="input" id="reg-email" name="email" type="email" required autocomplete="email" placeholder="sara@example.com">
          </div>

          <div class="form-field">
            <label for="reg-phone">Mobile phone</label>
            <input class="input tabular" id="reg-phone" name="phone" type="tel" required pattern="01[0-9]{9}" maxlength="11" title="11 digits starting with 01" placeholder="01012345678">
            <span class="field-hint">11 digits starting with 01</span>
          </div>

          <div class="form-field">
            <label for="reg-password">Password</label>
            <input class="input" id="reg-password" name="password" type="password" required minlength="6" autocomplete="new-password" placeholder="At least 6 characters">
          </div>

          <div class="form-field">
            <label for="reg-plan">Insurance plan</label>
            <select class="select" id="reg-plan" name="insurance_plan_code">
              <option value="">None (self-pay)</option>
              <option value="BASIC">BASIC — Basic Health</option>
              <option value="GOLD">GOLD — Gold Care</option>
              <option value="STAFF">STAFF — University Staff</option>
            </select>
          </div>

          <button class="btn btn-primary btn-block" type="submit">Create account</button>
        </form>

        <p class="auth-switch">
          Already registered? <a href="<c:out value='${loginPageUrl}' />">Sign in</a>
        </p>
      </div>
    </main>
  </div>
</body>
</html>
