/* Flat-floor rolling dynamics with signed raw motor inputs. The shelf controller
   runs outside the plant, at the same 20 ms timestep as Arena Island.step. */
(function (root) {
  'use strict';
  if (typeof module !== 'undefined') require('../arena/parts.js');
  const { VBUG, SEEBUG } = root;
  const { EffortCell } = typeof module !== 'undefined' ? require('../style/effortcell.js') : root;
  VBUG.load(VBUG.parts);

  const dt = 0.02;
  const arena = { width: 2, height: 1.5, radius: 0.0365 };
  const start = [1, 0.9];
  const reach = 0.07;
  const parts = { bearing: 'bearing_s3', steer: 'steer_s1', eyes: 12 };
  const steeringPairs = [
    [parts.bearing, parts.steer],
    ['bearing_s1', 'steer_s2'],
    ['bearing_s2', 'steer_s3']
  ];
  const floors = {
    nominal: { grip: 0.45, rollingResistance: 0.012 },
    slick: { grip: 0.025, rollingResistance: 0.006 }
  };
  // Starting assumptions. Fit these to raw motor trials on the robot.
  const mass = 0.18;
  const rimMass = 0.55 * mass;  // effective shell inertia divided by radius squared
  const yawInertia = 0.5 * mass * arena.radius ** 2;
  const torqueAtFullPower = 0.024;
  const gravity = 9.81;
  const pulseSeconds = 0.6;
  const stoppedSpeed = 0.015;
  const clamp = (x, limit = 1) => Math.max(-limit, Math.min(limit, x));
  const norm = ([x, y]) => Math.hypot(x, y);
  const dot = ([x, y], [u, v]) => x * u + y * v;

  // Body parameters a worn or weak ball may differ in (defaults = the fitted twin).
  // motorTau: motor lag (s); torque: battery sag (x full power); yaw: carriage turn
  // gain; imbalance: right motor weaker by this fraction (negative: left weaker).
  const nominalBody = { motorTau: 0.09, torque: 1, yaw: 24, imbalance: 0 };

  class RollingBall {
    constructor(floor = floors.nominal, body = nominalBody) {
      this.floor = floor;
      this.body = body;
      this.pos = start.slice();
      this.th = -Math.PI / 2;
      this.velocity = [0, 0];
      // Shell angular velocity in the ground plane, expressed as Rωy and −Rωx.
      this.rim = [0, 0];
      this.yawRate = 0;
      this.motors = [0, 0];
      this.distance = 0;
      this.driveWork = 0;
      this.brakeWork = 0;
      this.motorLoad = 0;
      this.effort = 0;
      this.hitWall = false;
    }

    get speed() { return norm(this.velocity); }
    get shellRate() { return norm(this.rim) / arena.radius; }
    get slip() { return Math.hypot(this.rim[0] - this.velocity[0], this.rim[1] - this.velocity[1]); }
    get heading() { return ((this.th * 180 / Math.PI + 90) % 360 + 360) % 360; }
    get kineticEnergy() {
      return 0.5 * (mass * dot(this.velocity, this.velocity) + rimMass * dot(this.rim, this.rim) +
        yawInertia * this.yawRate ** 2);
    }

    copy() {
      return Object.assign(new RollingBall(this.floor, this.body), this);
    }

    step(left, right) {
      if (this.hitWall) return;
      if (!Number.isFinite(left) || !Number.isFinite(right)) throw new RangeError('Motor commands must be finite.');
      const { grip, rollingResistance } = this.floor;
      const { motorTau, torque, yaw, imbalance } = this.body;
      const motorResponse = -Math.expm1(-dt / motorTau);
      const strength = [1 + Math.min(0, imbalance), 1 - Math.max(0, imbalance)].map((k) => k * torque);
      this.motors = [left, right].map((input, i) => this.motors[i] + motorResponse * (strength[i] * clamp(input, 255) / 255 - this.motors[i]));
      const common = (this.motors[0] + this.motors[1]) / 2;
      const differential = (this.motors[0] - this.motors[1]) / 2;
      this.motorLoad = dot(this.motors, this.motors) / 2;
      this.effort += this.motorLoad * dt;

      // Effective yaw response of the carriage. Differential motor torque turns
      // its drive axis; linear momentum stays in world coordinates.
      const oldYawRate = this.yawRate;
      this.yawRate += dt * (yaw * differential - 4.5 * this.yawRate);
      this.th += dt * this.yawRate;
      const forward = [Math.cos(this.th), Math.sin(this.th)];
      const side = [-forward[1], forward[0]];
      const oldRimSpeed = dot(this.rim, forward);
      const appliedForce = torqueAtFullPower * common / arena.radius;
      const driveForce = appliedForce - 0.017 * oldRimSpeed / arena.radius;
      const sideForce = -0.5 * dot(this.rim, side);
      this.rim = this.rim.map((rim, i) => rim + dt * (driveForce * forward[i] + sideForce * side[i]) / rimMass);
      // Integrate signed actuator work before the separate floor impulse.
      const rollWork = appliedForce * (oldRimSpeed + dot(this.rim, forward)) * dt / 2;
      const yawWork = yawInertia * yaw * differential * (oldYawRate + this.yawRate) * dt / 2;
      this.driveWork += Math.max(0, rollWork) + Math.max(0, yawWork);
      this.brakeWork += Math.max(0, -rollWork) + Math.max(0, -yawWork);

      const drag = Math.max(0, 1 - rollingResistance * gravity * dt / Math.max(this.speed, 1e-9));
      this.velocity = this.velocity.map((v) => v * drag);
      // Apply equal and opposite floor impulses to translation and shell
      // rotation. Coulomb friction caps the correction when the shell slips.
      const impulse = this.rim.map((rim, i) => (rim - this.velocity[i]) / (1 / mass + 1 / rimMass));
      const friction = Math.min(1, grip * mass * gravity * dt / Math.max(norm(impulse), 1e-9));
      this.velocity = this.velocity.map((v, i) => v + friction * impulse[i] / mass);
      this.rim = this.rim.map((rim, i) => rim - friction * impulse[i] / rimMass);

      const delta = this.velocity.map((v) => v * dt);
      const bounds = [arena.width, arena.height];
      let fraction = 1;
      for (let i = 0; i < 2; i++) {
        const proposed = this.pos[i] + delta[i];
        const lower = arena.radius;
        const upper = bounds[i] - arena.radius;
        if (proposed < lower || proposed > upper) {
          const wall = proposed < lower ? lower : upper;
          fraction = Math.min(fraction, Math.max(0, (wall - this.pos[i]) / delta[i]));
        }
      }
      this.pos = this.pos.map((v, i) => v + fraction * delta[i]);
      this.distance += fraction * norm(delta);
      if (fraction < 1) {
        this.hitWall = true;
        this.velocity = [0, 0];
        this.rim = [0, 0];
        this.yawRate = 0;
        this.motors = [0, 0];
      }
    }
  }

  class ShelfController {
    constructor([bearing, steer] = steeringPairs[0]) {
      this.seer = new SEEBUG.Seer(bearing, steer, parts.eyes);
    }

    step(observation, goal) {
      const { pos, th, velocity, yawRate } = observation;
      const range = Math.hypot(goal[0] - pos[0], goal[1] - pos[1]);
      const signal = SEEBUG.ringEyes(pos, th, [goal], parts.eyes);
      const steer = this.seer.step(signal);
      const forwardSpeed = dot(velocity, [Math.cos(th), Math.sin(th)]);
      const target = Math.min(0.31, Math.max(0, (range - 0.034) * 1.8));
      const drive = clamp(0.60 * target + 1.7 * (target - forwardSpeed), 0.65);
      const turn = clamp(1.05 * steer - 0.09 * yawRate, 0.62);
      return [drive + turn, drive - turn].map((power) => Math.round(255 * clamp(power)));
    }
  }

  class TrialController {
    constructor(shelfCount, energyWeight) {
      this.pairs = steeringPairs.slice(0, shelfCount);
      this.controllers = this.pairs.map((pair) => new ShelfController(pair));
      this.previous = [0, 0];
      this.choice = null;
      this.energyWeight = energyWeight;
    }

    step(estimate, goal) {
      const observed = observationOf(estimate);
      const candidates = this.controllers.map((controller, i) => [
        this.pairs[i].join(' / '), controller.step(observed, goal)
      ]);
      candidates.push(
        ['coast', [0, 0]], ['forward', [100, 100]], ['reverse', [-100, -100]],
        ['pivot right', [115, -115]], ['pivot left', [-115, 115]],
        ['nudge forward', [24, 24]], ['nudge back', [-24, -24]],
        ['nudge right', [35, -35]], ['nudge left', [-35, 35]]
      );
      let bestCost = Infinity;
      let winner;
      for (const candidate of candidates) {
        const [, command] = candidate;
        const clone = estimate.copy();
        for (let tick = 0; tick < 20 && !clone.hitWall; tick++) clone.step(...command);
        const offset = [goal[0] - clone.pos[0], goal[1] - clone.pos[1]];
        const distance = norm(offset);
        const facing = dot(offset, [Math.cos(clone.th), Math.sin(clone.th)]) / Math.max(distance, 1e-9);
        const expectedSpeed = Math.min(0.30, Math.max(0, (distance - reach / 2) * 2));
        const change = Math.abs(command[0] - this.previous[0]) + Math.abs(command[1] - this.previous[1]);
        const workCost = 0.20 * (clone.driveWork - estimate.driveWork) +
          0.08 * (clone.brakeWork - estimate.brakeWork);
        const effortCost = 0.30 * (clone.effort - estimate.effort);
        const cost = distance + 0.14 * Math.min(1, distance / 0.20) * (1 - facing) +
          0.23 * Math.max(0, clone.speed - expectedSpeed) + 0.018 * change / 255 +
          this.energyWeight * (workCost + effortCost) +
          (clone.hitWall ? 2 : 0);
        if (cost < bestCost) {
          bestCost = cost;
          winner = candidate;
        }
      }
      [this.choice, this.previous] = winner;
      return this.previous;
    }
  }

  class LagPredictor {
    constructor(horizonTicks, floor = floors.nominal) {
      this.estimate = new RollingBall(floor);
      this.history = Array.from({ length: horizonTicks }, () => [0, 0]);
    }

    forecast(observation) {
      // Correct the measured pose and motion at the observation timestamp.
      // Shell speed and actuator state come from the predictor's own history.
      Object.assign(this.estimate, observation, { hitWall: false });
      const prediction = this.estimate.copy();
      for (const command of this.history) prediction.step(...command);
      return prediction;
    }

    record(command) {
      this.history.push(command);
      this.estimate.step(...this.history.shift());
    }
  }

  function observationOf(ball) {
    const { pos, th, velocity, yawRate } = ball;
    return { pos, th, velocity, yawRate };
  }

  function ticksFor(delayMs) {
    if (!Number.isFinite(delayMs) || delayMs < 0 || delayMs > 300) throw new RangeError('Delays must be between 0 and 300 ms.');
    return Math.round(delayMs / (1000 * dt));
  }

  class Twin {
    constructor({
      floor = 'nominal', delayMs = 80, observationDelayMs = delayMs,
      commandDelayMs = delayMs, predict = false, predictionFloor = 'nominal', left = 64, right = 64,
      trialShelfCount = null, energyWeight = 0, motorController = null
    } = {}) {
      if (!Object.hasOwn(floors, floor)) throw new RangeError('Choose a supported floor.');
      if (!Object.hasOwn(floors, predictionFloor)) throw new RangeError('Choose a supported prediction floor.');
      if (![left, right].every((power) => Number.isInteger(power) && Math.abs(power) <= 255)) {
        throw new RangeError('Raw motor power must be a whole number between −255 and 255.');
      }
      if (trialShelfCount !== null && (!predict || ![0, 1, steeringPairs.length].includes(trialShelfCount))) {
        throw new RangeError('Action trials require prediction and zero, one, or three shelf pairs.');
      }
      if (!Number.isFinite(energyWeight) || energyWeight < 0) throw new RangeError('Energy weight must be nonnegative.');
      if (motorController !== null && (typeof motorController !== 'function' || predict || trialShelfCount !== null)) {
        throw new TypeError('An external motor controller receives observations directly.');
      }
      this.ball = new RollingBall(floors[floor]);
      this.motorController = motorController;
      this.effortCell = new EffortCell();
      this.sustainedLoad = 0;
      this.controller = motorController ? null : new ShelfController();
      this.trials = trialShelfCount === null ? null : new TrialController(trialShelfCount, energyWeight);
      this.ticks = 0;
      this.status = 'running';
      this.command = [0, 0];
      this.applied = [0, 0];
      this.peakSlip = 0;
      this.pulse = [left, right];
      this.releaseDistance = null;
      this.coastingAtGoal = false;
      const observationTicks = ticksFor(observationDelayMs);
      const commandTicks = ticksFor(commandDelayMs);
      this.observations = Array.from({ length: observationTicks }, () => observationOf(this.ball));
      this.commands = Array.from({ length: commandTicks }, () => [0, 0]);
      this.predictor = predict ? new LagPredictor(observationTicks + commandTicks, floors[predictionFloor]) : null;
      this.forecast = null;
    }

    get time() { return this.ticks * dt; }

    step(goal) {
      if (this.status !== 'running') return;
      this.observations.push(observationOf(this.ball));
      const observation = this.observations.shift();
      this.lastObservation = observation;
      const predictedBall = this.predictor?.forecast(observation);
      this.forecast = predictedBall ? observationOf(predictedBall) : null;
      if (goal && this.motorController) {
        this.command = this.motorController(observation, goal, this.command);
      } else if (goal) {
        const estimate = this.forecast ?? observation;
        const range = Math.hypot(estimate.pos[0] - goal[0], estimate.pos[1] - goal[1]);
        this.coastingAtGoal = range <= reach && norm(estimate.velocity) < stoppedSpeed * 2;
        if (this.coastingAtGoal) {
          this.command = [0, 0];
          if (this.trials) this.trials.choice = 'settling';
        } else {
          this.command = this.trials ? this.trials.step(predictedBall, goal) : this.controller.step(estimate, goal);
        }
      } else {
        this.command = this.time < pulseSeconds ? this.pulse : [0, 0];
      }
      this.predictor?.record(this.command);
      const wasPulsing = this.applied === this.pulse;
      this.commands.push(this.command);
      this.applied = this.commands.shift();
      if (!goal && wasPulsing && this.applied !== this.pulse) this.releaseDistance = this.ball.distance;
      this.ball.step(...this.applied);
      this.sustainedLoad = Math.max(0, clamp(2 * this.effortCell.step(this.ball.motorLoad / 2)));
      this.ticks++;
      this.peakSlip = Math.max(this.peakSlip, this.ball.slip);
      const { ball } = this;
      const settled = ball.speed < stoppedSpeed && ball.shellRate < stoppedSpeed / arena.radius &&
        Math.abs(ball.yawRate) < 0.05 && norm(ball.motors) < 0.01;
      if (ball.hitWall) {
        this.status = 'wall';
        return;
      }
      if (goal) {
        const withinReach = Math.hypot(goal[0] - ball.pos[0], goal[1] - ball.pos[1]) <= reach;
        if ((this.motorController || this.coastingAtGoal) && settled && withinReach) this.status = 'reached';
      } else if (this.releaseDistance !== null && settled) {
        this.status = 'pulseComplete';
      }
      if (this.status === 'running' && this.time >= 12) this.status = 'timeout';
    }
  }

  const pulseProgram = (left, right) => 'async function startProgram() {\n  await rawMotor(' + left + ', ' + right + ', ' + pulseSeconds + ');\n}';
  const api = { Twin, RollingBall, nominalBody, ShelfController, TrialController, LagPredictor, arena, floors, pulseProgram, dt, start, reach };
  if (typeof module !== 'undefined') module.exports = api;
  else root.BoltTwin = api;
})(typeof window !== 'undefined' ? window : globalThis);
