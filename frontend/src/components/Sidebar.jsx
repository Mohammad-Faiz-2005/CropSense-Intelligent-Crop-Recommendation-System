// 
// CropSense  Sidebar Component
// Desktop-only secondary navigation, complements Navbar
// 

import { Link, useLocation } from "react-router-dom";

function Sidebar({ links = [] }) {
  const { pathname } = useLocation();

  if (links.length === 0) return null;

  return (
    <aside className="w-56 flex-shrink-0 hidden lg:block">
      <nav className="bg-white rounded-2xl shadow-card p-3 sticky top-20 space-y-1">
        {links.map((link) => {
          const isActive = pathname === link.path;
          return (
            <Link
              key={link.path}
              to={link.path}
              className={`flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-primary-50 text-primary-700"
                  : "text-gray-600 hover:bg-gray-50 hover:text-primary-600"
              }`}
            >
              {link.icon && <link.icon className="w-4 h-4 flex-shrink-0" />}
              {link.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

export default Sidebar;