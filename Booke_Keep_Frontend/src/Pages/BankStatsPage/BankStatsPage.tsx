import React from 'react';
import BankStatsList from '../../Components/Molecules/BankStatsList';

const BankStatsPage: React.FC = () => {
  return (
    <div className="invoice-list-page">
      <div className="invoice-list-page__container">
        <BankStatsList />
      </div>
    </div>
  );
};

export default BankStatsPage;
