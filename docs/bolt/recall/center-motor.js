export function centerMotor(base,sensitivity=12,reach=0.08){
  return {...base,centerField:{sensitivity,reach}};
}
