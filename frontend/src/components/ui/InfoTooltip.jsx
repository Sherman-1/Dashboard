import React, { useState } from 'react';
import { HelpCircle } from 'lucide-react';

/**
 * InfoTooltip Component
 * Displays a small info icon that shows a tooltip on hover/click.
 * 
 * Props:
 * - text: The explanation text to display in the tooltip
 */
const InfoTooltip = ({ text }) => {
    const [isVisible, setIsVisible] = useState(false);

    return (
        <span className="relative inline-block ml-2">
            <button
                type="button"
                className="text-slate-400 hover:text-blue-500 focus:outline-none transition-colors"
                onMouseEnter={() => setIsVisible(true)}
                onMouseLeave={() => setIsVisible(false)}
                onClick={() => setIsVisible(!isVisible)}
                aria-label="More information"
            >
                <HelpCircle size={16} />
            </button>

            {isVisible && (
                <div className="absolute z-50 w-72 p-3 text-sm text-slate-700 bg-white border border-slate-200 rounded-lg shadow-lg left-0 top-6 transform">
                    <div className="absolute -top-2 left-2 w-3 h-3 bg-white border-l border-t border-slate-200 rotate-45"></div>
                    <p className="leading-relaxed">{text}</p>
                </div>
            )}
        </span>
    );
};

export default InfoTooltip;
