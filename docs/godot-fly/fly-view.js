// Same-origin display bridge for the embedded Godot export. Godot retains
// the clock, inputs, controller, trajectory, fruit and native fallback.
(function () {
  let overlay, kit;
  window.davinciFly = {
    paint(x,y) {
      if (parent === window) return false;
      let host;
      try { host = parent.DaVinciView; } catch { return false; }
      if (!host || !host.active) {
        if (overlay) overlay.hidden = true;
        return false;
      }
      if (!overlay) {
        overlay = document.createElement('canvas');
        overlay.width = 640;
        overlay.height = 400;
        overlay.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none';
        document.body.appendChild(overlay);
        kit = parent.Pyro.kit(overlay.getContext('2d'));
      }
      overlay.hidden = false;
      kit.ctx.clearRect(0,0,640,400);
      for (const sign of [-1,1]) kit.ball(x-5,y+sign*11,7);
      kit.tube([[x-9,y],[x+7,y]], [3,3]);
      kit.ball(x+7,y,4);
      return true;
    }
  };
})();
