import { Composition } from "remotion";
import { Sumur } from "./Sumur";
import { DURATION, FPS } from "./data";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition id="Sumur" component={Sumur} durationInFrames={DURATION} fps={FPS} width={1080} height={1920} />
  );
};
