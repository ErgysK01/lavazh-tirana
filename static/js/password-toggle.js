(function () {
  var eye = '<svg class="icon-show" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
  var eyeOff = '<svg class="icon-hide" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M3 3l18 18M10.6 10.6A3 3 0 0 0 12 15a3 3 0 0 0 2.4-1.2M6.1 6.3C4.2 7.6 2.8 9.5 2 12c1.6 3.6 5.1 7 10 7 1.7 0 3.2-.4 4.6-1.1M9.9 5.2A10 10 0 0 1 12 5c4.9 0 8.4 3.4 10 7a12 12 0 0 1-2.2 3.3"/></svg>';

  document.querySelectorAll('input[type="password"]').forEach(function (input) {
    var field = document.createElement('div');
    field.className = 'password-field';
    input.parentNode.insertBefore(field, input);
    field.appendChild(input);

    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'password-toggle';
    button.setAttribute('aria-label', 'Show password');
    button.setAttribute('aria-pressed', 'false');
    button.innerHTML = eye + eyeOff;
    field.appendChild(button);

    button.addEventListener('click', function () {
      var showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      button.classList.toggle('is-visible', !showing);
      button.setAttribute('aria-pressed', showing ? 'false' : 'true');
      button.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
      input.focus();
    });
  });
})();
