// AI Job Portal - UI animations
document.addEventListener('DOMContentLoaded', function () {

  // Auto-dismiss alerts after 5s
  document.querySelectorAll('.alert').forEach(function (el) {
    setTimeout(function () {
      el.style.transition = 'opacity .5s, transform .5s';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-10px)';
      setTimeout(function () { el.remove(); }, 500);
    }, 5000);
  });

  // Animate score ring to its target percentage
  document.querySelectorAll('.score-ring').forEach(function (ring) {
    var pct = parseFloat(ring.getAttribute('data-pct') || 0);
    ring.style.setProperty('--pct', 0);
    requestAnimationFrame(function () {
      setTimeout(function () { ring.style.setProperty('--pct', pct); }, 150);
    });
  });

  // Animate match bars to target width
  document.querySelectorAll('.match-bar > div').forEach(function (bar) {
    var w = bar.getAttribute('data-w') || '0';
    setTimeout(function () { bar.style.width = w + '%'; }, 200);
  });

  // Count-up animation for stat numbers
  document.querySelectorAll('[data-count]').forEach(function (el) {
    var target = parseInt(el.getAttribute('data-count'), 10);
    var cur = 0;
    var step = Math.max(1, Math.floor(target / 40));
    var t = setInterval(function () {
      cur += step;
      if (cur >= target) { cur = target; clearInterval(t); }
      el.textContent = cur;
    }, 30);
  });

  // Reveal on scroll
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('visible'); }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(function (el) { observer.observe(el); });

  // Animated typed subtitle on hero
  var typed = document.getElementById('typed');
  if (typed) {
    var words = JSON.parse(typed.getAttribute('data-words') || '[]');
    var wi = 0, ci = 0, deleting = false;
    function tick() {
      var word = words[wi] || '';
      if (!deleting) {
        typed.textContent = word.slice(0, ci++);
        if (ci > word.length) { deleting = true; setTimeout(tick, 1300); return; }
      } else {
        typed.textContent = word.slice(0, ci--);
        if (ci < 0) { deleting = false; wi = (wi + 1) % words.length; ci = 0; }
      }
      setTimeout(tick, deleting ? 45 : 80);
    }
    tick();
  }
});
