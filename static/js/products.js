/* ── Confirmation popup helper ─────────────────── */
function confirmAction(message, onConfirm) {
  const modal = document.getElementById('confirmModal');
  const msgEl = document.getElementById('confirmMessage');
  const btn   = document.getElementById('confirmOkBtn');
  if (!modal) return onConfirm();
  msgEl.textContent = message;
  const instance = new bootstrap.Modal(modal);
  instance.show();
  btn.onclick = function () {
    instance.hide();
    onConfirm();
  };
}

/* ── Add to Cart ───────────────────────────────── */
function addToCart(productColorId, sizeId, productName) {
  const color = document.querySelector('.color-swatch.selected');
  const size  = document.querySelector('.size-btn.selected');
  if (!color) { showToast('Please select a color first', 'warning'); return; }
  if (!size)  { showToast('Please select a size first', 'warning'); return; }
  confirmAction(`Add "${productName}" to your cart?`, function () {
    fetch('/cart/add/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
      body: JSON.stringify({
        product_color_id: color.dataset.colorId,
        size_id: size.dataset.sizeId
      })
    })
    .then(r => r.json())
    .then(data => {
      if (data.success) {
        showToast('Added to cart!', 'success');
        // update badge
        const badge = document.getElementById('cartBadge');
        if (badge) {
          badge.textContent = data.cart_count;
          badge.classList.remove('d-none');
        }
      } else {
        showToast(data.message || 'Login required', 'danger');
      }
    });
  });
}

/* ── Add to Favourites ─────────────────────────── */
function addToFavourite(productId, productName) {
  confirmAction(`Add "${productName}" to favourites?`, function () {
    fetch('/favourites/add/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
      body: JSON.stringify({ product_id: productId })
    })
    .then(r => r.json())
    .then(data => {
      if (data.success) showToast('Added to favourites!', 'success');
      else showToast(data.message || 'Login required', 'danger');
    });
  });
}

/* ── Toast helper ──────────────────────────────── */
function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer');
  const id = 'toast-' + Date.now();
  const colors = { success: '#198754', danger: '#dc3545', warning: '#ffc107' };
  const html = `
    <div id="${id}" class="toast align-items-center text-white border-0 show"
         style="background:${colors[type] || '#333'}; min-width:260px;" role="alert">
      <div class="d-flex">
        <div class="toast-body fw-semibold">${message}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto"
                data-bs-dismiss="toast"></button>
      </div>
    </div>`;
  container.insertAdjacentHTML('beforeend', html);
  setTimeout(() => document.getElementById(id)?.remove(), 3000);
}

/* ── CSRF cookie helper ────────────────────────── */
function getCookie(name) {
  const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
  return v ? v.pop() : '';
}

/* ── Color/Size selector ───────────────────────── */
document.addEventListener('DOMContentLoaded', function () {
  /* Color swatches */
  document.querySelectorAll('.color-swatch:not(.unavailable)').forEach(function (sw) {
    sw.addEventListener('click', function () {
      document.querySelectorAll('.color-swatch').forEach(s => s.classList.remove('selected'));
      this.classList.add('selected');
      /* Show sizes for this color */
      const colorId = this.dataset.colorId;
      document.querySelectorAll('.size-group').forEach(g => g.classList.add('d-none'));
      const group = document.querySelector(`.size-group[data-color-id="${colorId}"]`);
      if (group) group.classList.remove('d-none');
    });
  });

  /* Size buttons */
  document.querySelectorAll('.size-btn:not(.disabled)').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const group = this.closest('.size-group');
      group.querySelectorAll('.size-btn').forEach(b => b.classList.remove('selected'));
      this.classList.add('selected');
    });
  });

  /* Search live filter (product list page) */
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    searchInput.addEventListener('input', function () {
      const q = this.value.toLowerCase();
      document.querySelectorAll('.product-card-wrapper').forEach(function (card) {
        const name = card.dataset.name.toLowerCase();
        card.style.display = name.includes(q) ? '' : 'none';
      });
    });
  }
});