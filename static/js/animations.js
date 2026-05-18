// ============================================
// MONOLITH - ARCHITECTURAL ANIMATIONS
// Smooth, refined animations for premium UX
// ============================================

(function() {
  'use strict';

  // ==========================================
  // SCROLL REVEAL ANIMATIONS (Staggered)
  // ==========================================
  function initScrollReveal() {
    const reveals = document.querySelectorAll('.reveal, .reveal-left, .reveal-right');
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry, index) => {
        if (entry.isIntersecting) {
          // Stagger animations for sibling elements
          const siblings = entry.target.parentElement.querySelectorAll('.reveal, .reveal-left, .reveal-right');
          let delay = 0;
          siblings.forEach(sib => {
            if (sib === entry.target) {
              setTimeout(() => sib.classList.add('active'), delay);
            }
          });
          entry.target.classList.add('active');
        }
      });
    }, {
      threshold: 0.08,
      rootMargin: '0px 0px -40px 0px'
    });

    reveals.forEach(el => observer.observe(el));
  }

  // ==========================================
  // NAVBAR SCROLL EFFECT
  // ==========================================
  function initNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;

    let lastScroll = 0;
    window.addEventListener('scroll', () => {
      const currentScroll = window.scrollY;
      if (currentScroll > 50) {
        navbar.classList.add('scrolled');
      } else {
        navbar.classList.remove('scrolled');
      }
      lastScroll = currentScroll;
    }, { passive: true });
  }

  // ==========================================
  // SMOOTH SCROLL
  // ==========================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function(e) {
        const href = this.getAttribute('href');
        if (href !== '#' && href !== '') {
          e.preventDefault();
          const target = document.querySelector(href);
          if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        }
      });
    });
  }

  // ==========================================
  // BUTTON RIPPLE EFFECT
  // ==========================================
  function initButtonRipple() {
    document.querySelectorAll('.btn').forEach(button => {
      button.addEventListener('click', function(e) {
        const ripple = document.createElement('span');
        const rect = this.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
          position: absolute;
          width: ${size}px;
          height: ${size}px;
          left: ${x}px;
          top: ${y}px;
          border-radius: 50%;
          background: rgba(255, 255, 255, 0.35);
          transform: scale(0);
          animation: ripple 0.6s ease-out;
          pointer-events: none;
        `;
        
        this.style.position = 'relative';
        this.style.overflow = 'hidden';
        this.appendChild(ripple);
        setTimeout(() => ripple.remove(), 600);
      });
    });
    
    if (!document.getElementById('ripple-style')) {
      const style = document.createElement('style');
      style.id = 'ripple-style';
      style.textContent = '@keyframes ripple { to { transform: scale(4); opacity: 0; } }';
      document.head.appendChild(style);
    }
  }

  // ==========================================
  // NUMBER COUNTER ANIMATION
  // ==========================================
  function initNumberCounter() {
    const counters = document.querySelectorAll('[data-count]');
    
    const animateCounter = (counter) => {
      const target = parseInt(counter.dataset.count);
      const duration = parseInt(counter.dataset.duration) || 2000;
      const startTime = performance.now();
      
      const easeOutQuart = t => 1 - Math.pow(1 - t, 4);
      
      const updateCounter = (currentTime) => {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const easedProgress = easeOutQuart(progress);
        const current = Math.floor(easedProgress * target);
        
        counter.textContent = current + (target >= 99 ? '+' : '%');
        
        if (progress < 1) {
          requestAnimationFrame(updateCounter);
        } else {
          counter.textContent = target + (target >= 99 ? '+' : '%');
        }
      };
      
      requestAnimationFrame(updateCounter);
    };
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });
    
    counters.forEach(counter => observer.observe(counter));
  }

  // ==========================================
  // IMAGE LAZY LOAD FADE
  // ==========================================
  function initLazyLoad() {
    document.querySelectorAll('img[loading="lazy"]').forEach(img => {
      img.style.opacity = '0';
      img.style.transition = 'opacity 0.5s ease';
      
      if (img.complete) {
        img.style.opacity = '1';
      } else {
        img.addEventListener('load', () => { img.style.opacity = '1'; });
      }
    });
  }

  // ==========================================
  // FORM INPUT ANIMATIONS
  // ==========================================
  function initFormAnimations() {
    document.querySelectorAll('.form-group input, .form-group textarea, .form-group select').forEach(input => {
      input.addEventListener('focus', () => input.parentElement.classList.add('focused'));
      input.addEventListener('blur', () => {
        if (!input.value) input.parentElement.classList.remove('focused');
      });
    });
  }

  // ==========================================
  // SCROLL PROGRESS BAR
  // ==========================================
  function initScrollProgress() {
    const bar = document.createElement('div');
    bar.style.cssText = `
      position: fixed;
      top: 0;
      left: 0;
      height: 3px;
      background: linear-gradient(90deg, #A8516E, #D4AF37);
      width: 0%;
      z-index: 10001;
      transition: width 0.15s ease;
      border-radius: 0 2px 2px 0;
    `;
    document.body.appendChild(bar);
    
    window.addEventListener('scroll', () => {
      const h = document.documentElement.scrollHeight - document.documentElement.clientHeight;
      bar.style.width = (window.scrollY / h) * 100 + '%';
    }, { passive: true });
  }

  // ==========================================
  // PARALLAX SUBTLE EFFECT ON HERO
  // ==========================================
  function initParallax() {
    const hero = document.querySelector('.hero');
    if (!hero) return;

    const shapes = hero.querySelectorAll('.shape');
    if (!shapes.length) return;

    window.addEventListener('scroll', () => {
      const scroll = window.scrollY;
      if (scroll > hero.offsetHeight) return;
      
      shapes.forEach((shape, i) => {
        const speed = 0.03 + (i * 0.015);
        shape.style.transform = `translateY(${scroll * speed}px)`;
      });
    }, { passive: true });
  }

  // ==========================================
  // 3D MOUSE TRACKING TILT
  // ==========================================
  function init3DTilt() {
    const cards = document.querySelectorAll('.card-3d');
    
    cards.forEach(card => {
      card.addEventListener('mousemove', e => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        const centerX = rect.width / 2;
        const centerY = rect.height / 2;
        
        const rotateX = (y - centerY) / 10;
        const rotateY = (centerX - x) / 10;
        
        card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateZ(10px)`;
      });
      
      card.addEventListener('mouseleave', () => {
        card.style.transform = `perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)`;
      });
    });
  }

  // ==========================================
  // INITIALIZE ALL
  // ==========================================
  function init() {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', runAnimations);
    } else {
      runAnimations();
    }
  }

  function runAnimations() {
    try {
      initScrollReveal();
      initNavbarScroll();
      initSmoothScroll();
      initButtonRipple();
      initNumberCounter();
      initLazyLoad();
      initFormAnimations();
      initScrollProgress();
      initParallax();
      init3DTilt();
    } catch (error) {
      console.error('Animation error:', error);
    }
  }

  init();
})();
