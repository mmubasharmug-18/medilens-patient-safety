import { motion } from "framer-motion";
import { item } from "./motion.js";

export default function GlassCard({ interactive = false, className = "", children, ...rest }) {
  return (
    <motion.div
      variants={item}
      whileHover={interactive ? { y: -4 } : undefined}
      transition={{ type: "spring", stiffness: 300, damping: 24 }}
      className={`glass-card ${interactive ? "interactive" : ""} ${className}`}
      {...rest}
    >
      {children}
    </motion.div>
  );
}
