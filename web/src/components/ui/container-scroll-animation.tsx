import { useRef, type ReactNode } from "react";
import { useScroll, useTransform, motion, useReducedMotion } from "framer-motion";

export function ContainerScroll({ titleComponent, children }: { titleComponent: ReactNode; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const still = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  const rotateX = useTransform(scrollYProgress, [0, 1], [still ? 0 : 20, 0]);
  return (
    <div ref={ref} className="px-4 py-16" style={{ perspective: 1000 }}>
      <div className="mx-auto max-w-5xl text-center">{titleComponent}</div>
      <motion.div style={{ rotateX }} className="mx-auto mt-10 max-w-5xl rounded-3xl border-4 border-slate-500 bg-[#0f2a3a] p-4 shadow-2xl">
        {children}
      </motion.div>
    </div>
  );
}
