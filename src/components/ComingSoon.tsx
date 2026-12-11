import { notice } from "../content";
import { NoticeFrame } from "./ornaments";
import "./ComingSoon.css";

export function ComingSoon() {
  return (
    <p className="notice">
      <NoticeFrame />
      <span className="notice__lead">{notice.lead}</span>
      <strong className="notice__main">{notice.main}</strong>
    </p>
  );
}
