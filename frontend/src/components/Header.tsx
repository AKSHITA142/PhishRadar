import React from "react";
import { Link, useLocation } from "react-router-dom";
import { ShieldCheck, ArrowUpRight } from "lucide-react";

export const Header: React.FC = () => {
  const location = useLocation();

  const navLinks = [
    { name: "Analyze", path: "/" },
    { name: "History", path: "/history" },
    { name: "How it works", path: "/how-it-works" },
  ];

  return (
    <header className="site-header sticky top-0 z-30">
      <div className="site-header-inner h-full flex items-center justify-between gap-4">
        {/* Brand Logo */}
        <Link
          to="/"
          className="flex items-center gap-3 text-text-main font-bold text-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-brand rounded-btn shrink-0"
          aria-label="PhishGuard Home"
        >
          <div className="brand-mark w-9 h-9 rounded-[12px] flex items-center justify-center text-white">
            <ShieldCheck className="w-[21px] h-[21px]" strokeWidth={2.3} />
          </div>
          <span className="tracking-tight">PhishGuard<span className="text-brand">.</span></span>
        </Link>

        {/* Navigation */}
        <nav className="flex items-center gap-1 sm:gap-2" aria-label="Main Navigation">
          {navLinks.map((link) => {
            const isActive = link.path === "/" ? location.pathname === "/" : location.pathname.startsWith(link.path);
            return (
              <Link
                key={link.path}
                to={link.path}
                className={`nav-link ${isActive ? "nav-link-active" : ""} min-h-[40px] px-3 sm:px-3.5 py-2 text-xs sm:text-sm font-semibold rounded-xl transition-colors flex items-center`}
              >
                {link.name}
              </Link>
            );
          })}
          <Link to="/" className="hidden sm:inline-flex button-primary items-center gap-2 ml-1 min-h-[40px] px-4 rounded-xl text-white text-sm font-semibold transition-colors">
            Analyze now <ArrowUpRight className="w-4 h-4" />
          </Link>
        </nav>
      </div>
    </header>
  );
};
