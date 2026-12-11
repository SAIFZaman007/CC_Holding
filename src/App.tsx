import { Backdrop } from "./components/Backdrop";
import { Brand } from "./components/Brand";
import { ComingSoon } from "./components/ComingSoon";
import { Features } from "./components/Features";
import { Headline } from "./components/Headline";
import "./components/Layout.css";

export function App() {
  return (
    <main className="holding">
      <Backdrop />
      <div className="stage">
        <div className="column">
          <Brand />
          <Headline />
          <ComingSoon />
        </div>
        <Features />
      </div>
    </main>
  );
}
