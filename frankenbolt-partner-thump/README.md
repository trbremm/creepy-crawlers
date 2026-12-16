# Hearing a knock during a push

Both Atlas genomes have the frozen 16-direction tap field from the listening board. It reads three accelerometer channels in g and the delivered roll. Its first second estimates the baseline and should be quiet. It remembers a push for 1.4 seconds. During that interval the ear learns a dominant vibration axis from the second moment of past samples. Strong transverse outliers carry less weight when updating the axis. This is a supplied geometric filter around the learned detector. It assumes a stable direction, without commanding calibration motions.

A pulse excites one internal site of the existing voice lattice. The volume supplies the movement intent. The ear has no assigned gesture or direction. It does not interpret speech. A missing accelerometer resets calibration. Restart within a continuous stream restores the recurrent field, calibration, axis estimate and pulse timing. A new session recalibrates.

## Reproduce

Run from the repository root.

```
python -m pandora verify frankenbolt-partner-thump
python -m pandora grow "Add the thump ear too (but improve it)" --body Frankenbolt --test partner_thump --out fresh-ear
```

Use the partner_thump worker with rawEar=True to remove the projection or muteThump=True to disconnect its voice contact while preserving all other inputs. The separate private command python -m pandora.partner_thump_memory forks .yang/partner-atlas-01 into a new ignored folder. It leaves the active pair unchanged.

## Evidence and limits

The bench varies horizontal push axis, amplitude, noise and timestamp jitter over 32 fresh seeds. Each 62-frame sequence has nine impulses, the first two before the axis settles. At frame 48 the matched comparison adds a 0.16 g impulse either vertically or along the push. These are synthetic inputs at roughly 10 Hz. The original field fires on every push, with or without a knock. The improved ear fires on the first two pushes in each sequence, then on 32/32 transverse knocks and 0/32 aligned knocks. A stationary BOLT recording gives no hits, and adding a 0.25 g spike gives one hit at frame 13.

On seed 2401, both brains change their intent at frame 49 when the contact is connected versus muted from frame 47. A full contact cut restores the Atlas outputs and inherited state. A fresh worker resumes exactly at frame 47. These are matched packet replays. They do not measure actual rolling, changing vibration directions, movement during calibration, or impacts lost between samples. No live motors or model services were used.
