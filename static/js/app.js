(function(){
  function fillDistrict(citySelect){
    const form = citySelect.closest('form') || document;
    const districtSelect = form.querySelector('[data-district-select]');
    if(!districtSelect) return;
    const current = districtSelect.dataset.current || districtSelect.value || '';
    const city = citySelect.value;
    const list = (window.KITAP_DISTRICTS && window.KITAP_DISTRICTS[city]) || [];
    districtSelect.innerHTML = '<option value="">Tüm ilçeler</option>';
    if(districtSelect.name === 'district' && citySelect.closest('.auth-card, .big-form, .settings-card')) districtSelect.innerHTML = '<option value="">İlçe seç</option>';
    list.forEach(function(d){
      const opt = document.createElement('option'); opt.value = d; opt.textContent = d;
      if(d === current) opt.selected = true;
      districtSelect.appendChild(opt);
    });
  }
  document.querySelectorAll('[data-city-select]').forEach(function(sel){ fillDistrict(sel); sel.addEventListener('change', function(){ const ds=(sel.closest('form')||document).querySelector('[data-district-select]'); if(ds) ds.dataset.current=''; fillDistrict(sel); }); });
  const donation = document.getElementById('donationCheck');
  const price = document.getElementById('priceInput');
  if(donation && price){
    function sync(){ price.disabled = donation.checked; price.required = !donation.checked; if(donation.checked) price.value=''; }
    donation.addEventListener('change', sync); sync();
  }
})();

(function(){
  document.querySelectorAll('[data-carousel]').forEach(function(carousel){
    const items = Array.from(carousel.children);
    if(!items.length) return;
    let index = 0;
    function show(i){
      items.forEach(function(item, n){ item.classList.toggle('active', n === i); });
      const seconds = parseInt(items[i].dataset.duration || '5', 10);
      window.setTimeout(function(){ index = (index + 1) % items.length; show(index); }, Math.max(2, seconds) * 1000);
    }
    show(0);
  });
})();
