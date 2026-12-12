import { type AnimationClip, AnimationUtils } from 'three/webgpu';

// tools/blender/rider.py writes two complete strokes, each including its closing pose.
const FPS = 30;
const TURN_FRAMES = 30;
export const TURN_SECONDS = TURN_FRAMES / FPS;

/** Split halfway between keys. Float32 seconds put key 31 just below frame 31,
 * which otherwise starts the standing stroke one pose late and separates feet from pedals. */
export function riderClips(clip: AnimationClip) {
  const split = TURN_FRAMES + 0.5;
  return {
    seated: AnimationUtils.subclip(clip, 'seated', 0, split, FPS),
    standing: AnimationUtils.subclip(clip, 'standing', split, 2 * TURN_FRAMES + 1.5, FPS),
  };
}
