(function(root) {
  class Inward extends root.Quill {
    constructor(origin='edge', cut=false, card=root.INWARD_GENOME) {
      super(card.parent);
      this.extension = new root.InwardArbor(card,origin,cut);
    }
    step(...args) {
      const action = super.step(...args);
      for (const c of this.channels) this.extension.state.lanes[c.name].center=c.drive.E;
      return action;
    }
    save() {
      return {...super.save(), growth:structuredClone(this.extension.state),
        origin:this.extension.origin, cut:this.extension.cut};
    }
    restore(state) {
      super.restore(state);
      this.extension.state=structuredClone(state.growth);
      this.extension.origin=state.origin;
      this.extension.cut=state.cut;
      return this;
    }
  }
  root.Inward=Inward;
})(window);
