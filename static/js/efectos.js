// Efectos discretos de la tienda. No hacen nada si el sistema pide reducir el movimiento.
window.Efectos = (() => {
  const calma = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Corazón que crece y suelta unas pocas chispas
  function chispas(boton) {
    const icono = boton && boton.querySelector('.fa-heart');
    if (!icono || calma) return;
    icono.classList.remove('latido');
    void icono.offsetWidth;
    icono.classList.add('latido');
    const caja = icono.getBoundingClientRect();
    for (let i = 0; i < 6; i++) {
      const chispa = document.createElement('span');
      const angulo = (Math.PI * 2 * i) / 6;
      chispa.className = 'chispa';
      chispa.style.left = `${caja.left + caja.width / 2}px`;
      chispa.style.top = `${caja.top + caja.height / 2}px`;
      chispa.style.setProperty('--x', `${Math.cos(angulo) * 22}px`);
      chispa.style.setProperty('--y', `${Math.sin(angulo) * 22}px`);
      document.body.appendChild(chispa);
      setTimeout(() => chispa.remove(), 600);
    }
  }

  // Inclinación suave de las tarjetas (hasta 5 grados), solo con ratón
  function inclinar(contenedor) {
    if (!contenedor || calma || !window.matchMedia('(hover: hover)').matches) return;
    let activa = null;
    const soltar = () => { if (activa) activa.style.transform = ''; activa = null; };
    contenedor.addEventListener('mousemove', (e) => {
      let tarjeta = e.target;
      while (tarjeta && tarjeta.parentElement !== contenedor) tarjeta = tarjeta.parentElement;
      if (activa !== tarjeta) soltar();
      if (!tarjeta) return;
      activa = tarjeta;
      const r = tarjeta.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      tarjeta.style.transform = `perspective(900px) rotateY(${x * 5}deg) rotateX(${-y * 5}deg)`;
    });
    contenedor.addEventListener('mouseleave', soltar);
  }

  document.addEventListener('DOMContentLoaded', () => inclinar(document.getElementById('productsGrid')));
  return { chispas };
})();
