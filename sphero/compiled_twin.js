// Display taps read existing slots. Only drive_mps goes to the rolling twin.
window.CompiledTwin = class {
  constructor() {
    this.twin = FrankenParts.createTwin({start:[.32,.825]});
    this.dir = 1;
    this.knocks = [];
    this.step = instantiate(board.payload, brain => { this.brain = brain; });
    for (const button of document.querySelectorAll('[data-word]')) {
      button.onclick = () => {
        const word = button.dataset.word;
        this.knocks = K.example(K.words[word]).slice(0, -1);
        document.getElementById('heard').textContent = 'Queued “'+word+'” for the next tick';
        if (!playing) tick();
      };
    }
  }
  tick(beat) {
    const {drive_mps:drive, trace, parked, reverse} = this.step({
      x_m:this.twin.observe().position[0], beat, knocks:this.knocks
    });
    this.knocks = [];
    this.dir = reverse ? -1 : 1;
    const cmd = {speed:Math.abs(drive),heading:drive < 0 ? Math.PI : 0};
    for (let j=0;j<40;j++) this.twin.step(cmd);
    const obs=this.twin.observe(), p=trace.pulse, b=this.brain;
    if (trace.ear.word) this.lastWord=trace.ear.word;
    document.getElementById('heard').textContent =
      (parked?'Parked':'Free to roll')+' · '+(this.lastWord?'Heard “'+this.lastWord+'”':'Listening');
    return {t:b.t,beat,pred:p.tick,surprise:p.surprise,edit:p.edit,hold:p.held,gap:b.gap,
      repeat:b.repeat,plan:b.plan,n:p.cells,packet:p.packet,x:obs.position[0],
      velocity:obs.velocity[0],drive,parked,word:trace.ear.word};
  }
};
