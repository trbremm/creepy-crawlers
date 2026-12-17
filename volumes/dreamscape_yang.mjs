import {develop as waking} from './yang.mjs';
import {develop as dreaming} from './yang_dream.mjs';

export function develop(board,saved){
  return dreaming(waking,board,saved);
}
