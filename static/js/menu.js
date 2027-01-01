// Pliega el menú lateral del panel y recuerda la elección. Se carga en <head> para no parpadear.
(function () {
  const raiz = document.documentElement;
  const leer = () => { try { return localStorage.getItem('menu'); } catch (e) { return null; } };
  const guardar = (v) => { try { localStorage.setItem('menu', v); } catch (e) { /* sin memoria */ } };
  if (leer() === 'plegado') raiz.dataset.menu = 'plegado';

  document.addEventListener('DOMContentLoaded', () => {
    const boton = document.querySelector('.plegar-menu');
    if (!boton) return;
    const pintar = () => {
      const plegado = raiz.dataset.menu === 'plegado';
      boton.setAttribute('aria-expanded', String(!plegado));
      boton.title = plegado ? 'Expandir menú' : 'Contraer menú';
      document.querySelectorAll('aside .sidebar-item').forEach((a) => {
        a.title = plegado ? a.textContent.trim() : '';
      });
    };
    boton.addEventListener('click', () => {
      const plegado = raiz.dataset.menu !== 'plegado';
      if (plegado) raiz.dataset.menu = 'plegado'; else delete raiz.dataset.menu;
      guardar(plegado ? 'plegado' : 'abierto');
      pintar();
    });
    pintar();
  });
})();
