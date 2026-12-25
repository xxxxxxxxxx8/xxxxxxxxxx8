import { copy } from './make.js';

export default body => {
  const portrait = copy('#about .frame img');
  portrait.className = 'portrait';
  body.append(portrait, copy('#about .words'));
};
