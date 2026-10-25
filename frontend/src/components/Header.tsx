import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Shield } from "lucide-react";

export const Header: React.FC = () => {
  const location = useLocation();

  const navLinks = [
    { name: "Analyze", path: "/" },
    { name: "History", path: "/history" },
    { name: "How it works", path: "/how-it-works" },
  ];

  return (
    <header className="bg-card border-b border-border h-16 sticky top-0 z-30">
      <div className="max-w-content mx-auto px-4 h-full flex items-center justify-between">
        {/* Brand Logo */}
        <Link
          to="/"
          className="flex items-center gap-2.5 text-text-main font-bold text-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-brand rounded-btn"
          aria-label="PhishGuard Home"
        >
          <div className="w-8 h-8 rounded-btn bg-[#E6F4F2] flex items-center justify-center text-brand">
            <Shield className="w-5 h-5 text-brand" strokeWidth={2.5} />
          </div>
          <span>PhishGuard</span>
        </Link>

        {/* Navigation */}
        <nav className="flex items-center gap-1 sm:gap-2" aria-label="Main Navigation">
          {navLinks.map((link) => {
            const isActive = location.pathname === link.path;
            return (
              <Link
                key={link.path}
                to={link.path}
                className={`min-h-[44px] px-3.5 py-2.5 text-sm font-medium rounded-btn transition-colors flex items-center ${
                  isActive
                    ? "text-text-main bg-page font-semibold"
                    : "text-text-muted hover:text-text-main hover:bg-page"
                }`}
              >
                {link.name}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
