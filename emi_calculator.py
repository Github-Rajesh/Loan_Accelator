import React, { useState, useEffect } from 'react';
import { Download, Calculator, TrendingUp, AlertCircle, Info, DollarSign, Calendar, Percent, Zap } from 'lucide-react';

export default function LoanCalculator() {
  const [params, setParams] = useState({
    loanAmount: 7000000,
    annualRate: 12,
    emi: 77439,
    extraEmiPerYear: 1,
    emiIncreaseRate: 0
  });
  
  const [schedule, setSchedule] = useState([]);
  const [summary, setSummary] = useState(null);
  const [errors, setErrors] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [showTooltips, setShowTooltips] = useState({});

  useEffect(() => {
    calculateSchedule();
  }, [params]);

  const calculateSchedule = () => {
    const { loanAmount, annualRate, emi, extraEmiPerYear, emiIncreaseRate } = params;
    const monthlyRate = annualRate / 100 / 12;
    
    let balance = loanAmount;
    let month = 0;
    const scheduleData = [];
    
    while (balance > 0 && month < 600) {
      const year = Math.floor(month / 12) + 1;
      const emiThisMonth = emi * Math.pow(1 + emiIncreaseRate / 100, year - 1);
      const interest = balance * monthlyRate;
      const principal = Math.min(emiThisMonth - interest, balance);
      
      balance -= principal;
      
      scheduleData.push({
        month: month + 1,
        year,
        emi: emiThisMonth,
        interest,
        principal,
        balance: Math.max(balance, 0)
      });
      
      // Add extra EMI payments at year end
      if ((month + 1) % 12 === 0 && balance > 0 && extraEmiPerYear > 0) {
        for (let i = 0; i < extraEmiPerYear; i++) {
          const extraInterest = balance * monthlyRate;
          const extraPrincipal = Math.min(emiThisMonth - extraInterest, balance);
          balance -= extraPrincipal;
          
          scheduleData.push({
            month: month + 1 + (i + 1) * 0.1,
            year,
            emi: emiThisMonth,
            interest: extraInterest,
            principal: extraPrincipal,
            balance: Math.max(balance, 0),
            isExtra: true
          });
          
          if (balance <= 0) break;
        }
      }
      
      month++;
    }
    
    setSchedule(scheduleData);
    
    const totalInterest = scheduleData.reduce((sum, row) => sum + row.interest, 0);
    const totalPaid = scheduleData.reduce((sum, row) => sum + row.emi, 0);
    const totalMonths = scheduleData.length;
    const totalYears = (totalMonths / 12).toFixed(2);
    
    setSummary({
      totalYears,
      totalMonths,
      totalInterest,
      totalPaid,
      savings: 0
    });
  };

  const validateInput = (field, value) => {
    const numValue = parseFloat(value);
    const errors = {};
    
    switch (field) {
      case 'loanAmount':
        if (isNaN(numValue) || numValue <= 0) {
          errors.loanAmount = 'Loan amount must be a positive number';
        } else if (numValue > 100000000) {
          errors.loanAmount = 'Loan amount seems too high (max ₹10 crores)';
        }
        break;
      case 'annualRate':
        if (isNaN(numValue) || numValue < 0) {
          errors.annualRate = 'Interest rate must be a positive number';
        } else if (numValue > 50) {
          errors.annualRate = 'Interest rate seems too high (max 50%)';
        }
        break;
      case 'emi':
        if (isNaN(numValue) || numValue <= 0) {
          errors.emi = 'EMI must be a positive number';
        } else if (numValue > 1000000) {
          errors.emi = 'EMI seems too high (max ₹10 lakhs)';
        }
        break;
      case 'extraEmiPerYear':
        if (isNaN(numValue) || numValue < 0) {
          errors.extraEmiPerYear = 'Extra EMIs must be a non-negative number';
        } else if (numValue > 12) {
          errors.extraEmiPerYear = 'Extra EMIs cannot exceed 12 per year';
        }
        break;
      case 'emiIncreaseRate':
        if (isNaN(numValue) || numValue < 0) {
          errors.emiIncreaseRate = 'EMI increase rate must be a non-negative number';
        } else if (numValue > 20) {
          errors.emiIncreaseRate = 'EMI increase rate seems too high (max 20%)';
        }
        break;
    }
    
    return errors;
  };

  const handleParamChange = (field, value) => {
    const newValue = parseFloat(value) || 0;
    const validationErrors = validateInput(field, value);
    
    setParams(prev => ({ ...prev, [field]: newValue }));
    setErrors(prev => ({ ...prev, ...validationErrors }));
  };

  const toggleTooltip = (field) => {
    setShowTooltips(prev => ({ ...prev, [field]: !prev[field] }));
  };

  const applyPreset = (presetName) => {
    const presets = {
      home: { loanAmount: 5000000, annualRate: 8.5, emi: 50000, extraEmiPerYear: 1, emiIncreaseRate: 0 },
      car: { loanAmount: 800000, annualRate: 10.5, emi: 15000, extraEmiPerYear: 0, emiIncreaseRate: 0 },
      personal: { loanAmount: 2000000, annualRate: 12, emi: 25000, extraEmiPerYear: 0, emiIncreaseRate: 0 },
      business: { loanAmount: 10000000, annualRate: 14, emi: 100000, extraEmiPerYear: 2, emiIncreaseRate: 2 }
    };
    
    if (presets[presetName]) {
      setParams(presets[presetName]);
      setErrors({});
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0
    }).format(amount);
  };

  const downloadCSV = () => {
    const headers = ['Month', 'Year', 'EMI', 'Interest', 'Principal', 'Balance', 'Type'];
    const rows = schedule.map(row => [
      row.month.toFixed(1),
      row.year,
      row.emi.toFixed(2),
      row.interest.toFixed(2),
      row.principal.toFixed(2),
      row.balance.toFixed(2),
      row.isExtra ? 'Extra EMI' : 'Regular'
    ]);
    
    const csvContent = [
      headers.join(','),
      ...rows.map(row => row.join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'loan_repayment_schedule.csv';
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-4 md:p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Calculator className="h-12 w-12 text-blue-600" />
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Smart Loan Calculator
            </h1>
          </div>
          <p className="text-gray-600 text-lg max-w-2xl mx-auto">
            Calculate your loan repayment schedule with precision. Plan your finances better with our advanced EMI calculator.
          </p>
        </div>

        {/* Quick Presets */}
        <div className="bg-white rounded-2xl shadow-xl p-6 mb-6 border border-gray-100">
          <h2 className="text-xl font-semibold text-gray-700 mb-4 flex items-center gap-2">
            <Zap className="h-5 w-5 text-yellow-500" />
            Quick Presets
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <button
              onClick={() => applyPreset('home')}
              className="flex flex-col items-center p-4 bg-blue-50 hover:bg-blue-100 rounded-xl transition-all duration-200 hover:scale-105 border border-blue-200"
            >
              <div className="text-2xl mb-1">🏠</div>
              <span className="text-sm font-medium text-blue-700">Home Loan</span>
            </button>
            <button
              onClick={() => applyPreset('car')}
              className="flex flex-col items-center p-4 bg-green-50 hover:bg-green-100 rounded-xl transition-all duration-200 hover:scale-105 border border-green-200"
            >
              <div className="text-2xl mb-1">🚗</div>
              <span className="text-sm font-medium text-green-700">Car Loan</span>
            </button>
            <button
              onClick={() => applyPreset('personal')}
              className="flex flex-col items-center p-4 bg-purple-50 hover:bg-purple-100 rounded-xl transition-all duration-200 hover:scale-105 border border-purple-200"
            >
              <div className="text-2xl mb-1">💼</div>
              <span className="text-sm font-medium text-purple-700">Personal Loan</span>
            </button>
            <button
              onClick={() => applyPreset('business')}
              className="flex flex-col items-center p-4 bg-orange-50 hover:bg-orange-100 rounded-xl transition-all duration-200 hover:scale-105 border border-orange-200"
            >
              <div className="text-2xl mb-1">🏢</div>
              <span className="text-sm font-medium text-orange-700">Business Loan</span>
            </button>
          </div>
        </div>
        
        {/* Input Parameters */}
        <div className="bg-white rounded-2xl shadow-xl p-6 mb-6 border border-gray-100">
          <h2 className="text-2xl font-semibold text-gray-700 mb-6 flex items-center gap-2">
            <TrendingUp className="h-6 w-6 text-blue-600" />
            Loan Parameters
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700 flex items-center gap-2">
                <DollarSign className="h-4 w-4 text-green-600" />
                Loan Amount (₹)
                <button
                  onMouseEnter={() => toggleTooltip('loanAmount')}
                  onMouseLeave={() => toggleTooltip('loanAmount')}
                  className="relative"
                >
                  <Info className="h-4 w-4 text-gray-400 hover:text-gray-600" />
                  {showTooltips.loanAmount && (
                    <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-xs rounded-lg p-2 w-48 z-10">
                      The total amount you want to borrow
                    </div>
                  )}
                </button>
              </label>
              <input
                type="number"
                value={params.loanAmount}
                onChange={(e) => handleParamChange('loanAmount', e.target.value)}
                className={`w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                  errors.loanAmount ? 'border-red-300 bg-red-50' : 'border-gray-300 hover:border-gray-400'
                }`}
                placeholder="Enter loan amount"
                aria-label="Loan Amount in Indian Rupees"
                aria-describedby={errors.loanAmount ? "loanAmount-error" : "loanAmount-help"}
                aria-invalid={!!errors.loanAmount}
              />
              {errors.loanAmount && (
                <div id="loanAmount-error" className="flex items-center gap-1 text-red-600 text-sm" role="alert">
                  <AlertCircle className="h-4 w-4" />
                  {errors.loanAmount}
                </div>
              )}
            </div>
            
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700 flex items-center gap-2">
                <Percent className="h-4 w-4 text-red-600" />
                Annual Interest Rate (%)
                <button
                  onMouseEnter={() => toggleTooltip('annualRate')}
                  onMouseLeave={() => toggleTooltip('annualRate')}
                  className="relative"
                >
                  <Info className="h-4 w-4 text-gray-400 hover:text-gray-600" />
                  {showTooltips.annualRate && (
                    <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-xs rounded-lg p-2 w-48 z-10">
                      The yearly interest rate charged by the lender
                    </div>
                  )}
                </button>
              </label>
              <input
                type="number"
                step="0.1"
                value={params.annualRate}
                onChange={(e) => handleParamChange('annualRate', e.target.value)}
                className={`w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                  errors.annualRate ? 'border-red-300 bg-red-50' : 'border-gray-300 hover:border-gray-400'
                }`}
                placeholder="Enter interest rate"
              />
              {errors.annualRate && (
                <div className="flex items-center gap-1 text-red-600 text-sm">
                  <AlertCircle className="h-4 w-4" />
                  {errors.annualRate}
                </div>
              )}
            </div>
            
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700 flex items-center gap-2">
                <Calendar className="h-4 w-4 text-blue-600" />
                Monthly EMI (₹)
                <button
                  onMouseEnter={() => toggleTooltip('emi')}
                  onMouseLeave={() => toggleTooltip('emi')}
                  className="relative"
                >
                  <Info className="h-4 w-4 text-gray-400 hover:text-gray-600" />
                  {showTooltips.emi && (
                    <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-xs rounded-lg p-2 w-48 z-10">
                      Your monthly payment amount
                    </div>
                  )}
                </button>
              </label>
              <input
                type="number"
                value={params.emi}
                onChange={(e) => handleParamChange('emi', e.target.value)}
                className={`w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                  errors.emi ? 'border-red-300 bg-red-50' : 'border-gray-300 hover:border-gray-400'
                }`}
                placeholder="Enter EMI amount"
              />
              {errors.emi && (
                <div className="flex items-center gap-1 text-red-600 text-sm">
                  <AlertCircle className="h-4 w-4" />
                  {errors.emi}
                </div>
              )}
            </div>
            
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700 flex items-center gap-2">
                <Zap className="h-4 w-4 text-yellow-600" />
                Extra EMIs per Year
                <button
                  onMouseEnter={() => toggleTooltip('extraEmiPerYear')}
                  onMouseLeave={() => toggleTooltip('extraEmiPerYear')}
                  className="relative"
                >
                  <Info className="h-4 w-4 text-gray-400 hover:text-gray-600" />
                  {showTooltips.extraEmiPerYear && (
                    <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-xs rounded-lg p-2 w-48 z-10">
                      Additional EMI payments you plan to make each year
                    </div>
                  )}
                </button>
              </label>
              <input
                type="number"
                value={params.extraEmiPerYear}
                onChange={(e) => handleParamChange('extraEmiPerYear', e.target.value)}
                className={`w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                  errors.extraEmiPerYear ? 'border-red-300 bg-red-50' : 'border-gray-300 hover:border-gray-400'
                }`}
                placeholder="Enter extra EMIs"
              />
              {errors.extraEmiPerYear && (
                <div className="flex items-center gap-1 text-red-600 text-sm">
                  <AlertCircle className="h-4 w-4" />
                  {errors.extraEmiPerYear}
                </div>
              )}
            </div>
            
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700 flex items-center gap-2">
                <TrendingUp className="h-4 w-4 text-green-600" />
                Annual EMI Increase (%)
                <button
                  onMouseEnter={() => toggleTooltip('emiIncreaseRate')}
                  onMouseLeave={() => toggleTooltip('emiIncreaseRate')}
                  className="relative"
                >
                  <Info className="h-4 w-4 text-gray-400 hover:text-gray-600" />
                  {showTooltips.emiIncreaseRate && (
                    <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-xs rounded-lg p-2 w-48 z-10">
                      Expected yearly increase in your EMI capacity
                    </div>
                  )}
                </button>
              </label>
              <input
                type="number"
                step="0.1"
                value={params.emiIncreaseRate}
                onChange={(e) => handleParamChange('emiIncreaseRate', e.target.value)}
                className={`w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                  errors.emiIncreaseRate ? 'border-red-300 bg-red-50' : 'border-gray-300 hover:border-gray-400'
                }`}
                placeholder="Enter increase rate"
              />
              {errors.emiIncreaseRate && (
                <div className="flex items-center gap-1 text-red-600 text-sm">
                  <AlertCircle className="h-4 w-4" />
                  {errors.emiIncreaseRate}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Summary */}
        {summary && (
          <div className="bg-white rounded-2xl shadow-xl p-6 mb-6 border border-gray-100">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6 gap-4">
              <h2 className="text-2xl font-semibold text-gray-700 flex items-center gap-2">
                <TrendingUp className="h-6 w-6 text-green-600" />
                Loan Summary
              </h2>
              <button
                onClick={downloadCSV}
                className="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-6 py-3 rounded-xl hover:from-blue-700 hover:to-purple-700 transition-all duration-200 hover:scale-105 shadow-lg"
              >
                <Download size={20} />
                Download Schedule
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-xl border border-blue-200 hover:shadow-lg transition-all duration-200">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-blue-700">Total Duration</p>
                  <Calendar className="h-5 w-5 text-blue-600" />
                </div>
                <p className="text-3xl font-bold text-blue-800">{summary.totalYears} years</p>
                <p className="text-sm text-blue-600 mt-1">{summary.totalMonths} payments</p>
              </div>
              <div className="bg-gradient-to-br from-red-50 to-red-100 p-6 rounded-xl border border-red-200 hover:shadow-lg transition-all duration-200">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-red-700">Total Interest</p>
                  <Percent className="h-5 w-5 text-red-600" />
                </div>
                <p className="text-3xl font-bold text-red-800">{formatCurrency(summary.totalInterest)}</p>
                <p className="text-sm text-red-600 mt-1">Interest paid</p>
              </div>
              <div className="bg-gradient-to-br from-green-50 to-green-100 p-6 rounded-xl border border-green-200 hover:shadow-lg transition-all duration-200">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-green-700">Total Amount</p>
                  <DollarSign className="h-5 w-5 text-green-600" />
                </div>
                <p className="text-3xl font-bold text-green-800">{formatCurrency(summary.totalPaid)}</p>
                <p className="text-sm text-green-600 mt-1">Total paid</p>
              </div>
              <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-6 rounded-xl border border-purple-200 hover:shadow-lg transition-all duration-200">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-purple-700">Principal</p>
                  <Calculator className="h-5 w-5 text-purple-600" />
                </div>
                <p className="text-3xl font-bold text-purple-800">{formatCurrency(params.loanAmount)}</p>
                <p className="text-sm text-purple-600 mt-1">Loan amount</p>
              </div>
            </div>
            
            {/* Additional Insights */}
            <div className="mt-6 p-4 bg-gray-50 rounded-xl">
              <h3 className="text-lg font-semibold text-gray-700 mb-3">Key Insights</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                  <span className="text-gray-600">
                    Interest to Principal Ratio: <span className="font-semibold text-gray-800">
                      {((summary.totalInterest / params.loanAmount) * 100).toFixed(1)}%
                    </span>
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                  <span className="text-gray-600">
                    Monthly Interest: <span className="font-semibold text-gray-800">
                      {formatCurrency(summary.totalInterest / summary.totalMonths)}
                    </span>
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-purple-500 rounded-full"></div>
                  <span className="text-gray-600">
                    Effective Rate: <span className="font-semibold text-gray-800">
                      {((summary.totalInterest / params.loanAmount) * 100 / parseFloat(summary.totalYears)).toFixed(2)}% p.a.
                    </span>
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Payment Schedule Table */}
        <div className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6 gap-4">
            <h2 className="text-2xl font-semibold text-gray-700 flex items-center gap-2">
              <Calendar className="h-6 w-6 text-indigo-600" />
              Payment Schedule
            </h2>
            <div className="flex items-center gap-2 text-sm text-gray-600">
              <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
              <span>Extra payments</span>
            </div>
          </div>
          
          <div className="overflow-x-auto">
            <div className="min-w-full">
              <table className="w-full text-sm">
                <thead className="bg-gradient-to-r from-gray-50 to-gray-100 sticky top-0">
                  <tr>
                    <th className="px-4 py-4 text-left font-semibold text-gray-700 border-b border-gray-200">Month</th>
                    <th className="px-4 py-4 text-left font-semibold text-gray-700 border-b border-gray-200">Year</th>
                    <th className="px-4 py-4 text-right font-semibold text-gray-700 border-b border-gray-200">EMI</th>
                    <th className="px-4 py-4 text-right font-semibold text-gray-700 border-b border-gray-200">Interest</th>
                    <th className="px-4 py-4 text-right font-semibold text-gray-700 border-b border-gray-200">Principal</th>
                    <th className="px-4 py-4 text-right font-semibold text-gray-700 border-b border-gray-200">Balance</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {schedule.map((row, idx) => (
                    <tr 
                      key={idx} 
                      className={`hover:bg-gray-50 transition-colors duration-150 ${
                        row.isExtra ? 'bg-yellow-50 hover:bg-yellow-100' : ''
                      } ${idx % 2 === 0 ? 'bg-white' : 'bg-gray-25'}`}
                    >
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <span className="font-medium">{row.month.toFixed(1)}</span>
                          {row.isExtra && (
                            <span className="px-2 py-1 text-xs font-medium bg-yellow-200 text-yellow-800 rounded-full">
                              Extra
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          Year {row.year}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right font-medium text-gray-900">
                        {formatCurrency(row.emi)}
                      </td>
                      <td className="px-4 py-3 text-right font-medium text-red-600">
                        {formatCurrency(row.interest)}
                      </td>
                      <td className="px-4 py-3 text-right font-medium text-green-600">
                        {formatCurrency(row.principal)}
                      </td>
                      <td className="px-4 py-3 text-right font-semibold text-gray-900">
                        {formatCurrency(row.balance)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          
          {schedule.length === 0 && (
            <div className="text-center py-12">
              <Calculator className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500 text-lg">Enter loan parameters to see payment schedule</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}