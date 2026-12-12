import { zoncolanOvaroCourseMap } from '../fixtures/course';
import { courseTablet } from './course-tablet';

courseTablet(
  zoncolanOvaroCourseMap,
  [
    ['Ovaro village', 0],
    ['summit spectators', 11320],
  ],
  ['grass', 'alps', 'village', 'murals', 'trees', 'fans', 'chalk'].map(
    (name) => 'zoncolan-' + name + '.webp',
  ),
);
