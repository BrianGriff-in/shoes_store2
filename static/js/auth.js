document.addEventListener('DOMContentLoaded', function () {

  // Delete account confirmation
  const deleteBtn = document.getElementById('delete-btn');
  if (deleteBtn) {
    deleteBtn.addEventListener('click', function (e) {
      const confirmed = confirm('Are you sure? This cannot be undone.');
      if (!confirmed) e.preventDefault();
    });
  }

  // Password match validation on register
  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    registerForm.addEventListener('submit', function (e) {
      const p1 = document.getElementById('password').value;
      const p2 = document.getElementById('confirm_password').value;
      if (p1 !== p2) {
        e.preventDefault();
        alert('Passwords do not match.');
      }
    });
  }

});