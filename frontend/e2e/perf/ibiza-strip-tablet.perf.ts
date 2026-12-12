import { ibizaCourseMap } from '../fixtures/course';
import { courseTablet } from './course-tablet';

// Leave room for warm-up plus the full moving minute before the road ends at 8,636 m.
courseTablet(
  ibizaCourseMap,
  [
    ['Sunset strip opening', 0],
    ['Final clubs and finish', 7500],
  ],
  [],
);
