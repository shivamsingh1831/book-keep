import { useState, useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';
import { Filter } from 'lucide-react';
import FilterEdit from '../../Cells/FilterEdit/FilterEdit';
import { ListingStatus } from '../InvoiceList/helpers/enum';
import './FilterMenu.scss';

interface FilterMenuProps {
  onApply: (filters: { search: string; status: ListingStatus }) => void;
}

const FILTERS = [
  ListingStatus.All,
  ListingStatus.Pending,
  ListingStatus.Approved,
];

function FilterMenu({ onApply }: Readonly<FilterMenuProps>) {
  const location = useLocation();
  const menuRef = useRef<HTMLDivElement>(null);

  const [isOpen, setIsOpen] = useState(false);
  const [isEditMode, setIsEditMode] = useState(true);
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState<ListingStatus>(ListingStatus.All);

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    setSearch(params.get('search') ?? '');
    setStatus((params.get('status') as ListingStatus) || ListingStatus.All);
  }, [location.search]);

  const toggleMenu = () => {
    setIsOpen(!isOpen);
    if (!isOpen) setIsEditMode(true); // Reset edit mode on reopen
  };

  const handleApply = () => {
    onApply({ search, status });
    setIsEditMode(true);
  };

  const handleClickOutside = (event: MouseEvent) => {
    if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
      setIsOpen(false);
    }
  };

  useEffect(() => {
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="filter-menu-header" ref={menuRef}>
      <button onClick={toggleMenu} className="filter-menu-trigger">
        <Filter size={20} />
      </button>

      {isOpen && (
        isEditMode ? (
          <FilterEdit
            search={search}
            status={status}
            onEdit={() => setIsEditMode(false)}
          />
        ) : (
          <div className="filter-menu-content">
            <div className="filter-group">
              <label htmlFor="search-input">Search Results</label>
              <input
                id="search-input"
                type="text"
                placeholder="Invoice Number"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

            <div className="filter-group">
              <label className="filter-label">Status</label>
              <div className="status-buttons" role="group">
                {FILTERS.map((s) => (
                  <button
                    key={s}
                    className={`filter-btn ${s === status ? 'active' : ''}`}
                    onClick={() => setStatus(s)}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <button className="apply-filters-btn" onClick={handleApply}>
              Apply Filters
            </button>
          </div>
        )
      )}
    </div>
  );
}

export default FilterMenu;
