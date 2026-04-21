"use client";

import { useEffect, useState } from "react";

export function ResizeHandle({
  onResize
}: {
  onResize: (delta: number) => void;
}) {
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    if (!dragging) {
      return;
    }

    const onMouseMove = (event: MouseEvent) => {
      onResize(event.movementX);
    };
    const onMouseUp = () => {
      setDragging(false);
    };

    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);

    return () => {
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
    };
  }, [dragging, onResize]);

  return (
    <div
      aria-hidden
      className="group flex w-4 cursor-col-resize items-center justify-center"
      onMouseDown={() => setDragging(true)}
    >
      <div className="h-16 w-[3px] rounded-full bg-[rgba(148,163,184,0.3)] transition-all duration-300 group-hover:h-24 group-hover:bg-gradient-to-b group-hover:from-[#6366f1] group-hover:to-[#8b5cf6] group-hover:shadow-lg group-hover:shadow-indigo-500/30" />
    </div>
  );
}