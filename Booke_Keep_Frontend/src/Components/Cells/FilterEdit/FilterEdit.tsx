import { ListingStatus } from '../../Molecules/InvoiceList/helpers/enum';
import './FilterEdit.scss';

interface FilterEditProps {
  search: string;
  status: ListingStatus;
  onEdit: () => void;
}

function FilterEdit({ search, status, onEdit }: Readonly<FilterEditProps>) {
  return (
    <div className="filter-edit-content">
      <span className="search-label">Search Result</span>
      <div className="search-result">{search || 'No Search Result'}</div>

      <span className="status-label">Status</span>
      <div className="status-result">{status}</div>

      <button className="apply-filters-btn" onClick={onEdit}>
        Edit Filters
      </button>
    </div>
  );
}

export default FilterEdit;
