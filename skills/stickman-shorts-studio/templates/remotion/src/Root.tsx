import { Composition } from "remotion";
import { Short } from "./Short";
import { DURATION, FPS } from "./data";

export const RemotionRoot: React.FC = () => {
  return <Composition id="Short" component={Short} durationInFrames={DURATION} fps={FPS} width={1080} height={1920} />;
};
