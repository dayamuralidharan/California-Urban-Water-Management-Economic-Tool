import warnings
import pandas as pd

class SupplyAssumptions:
    def __init__(self, globalAssumptions, inputDataLocations):
        warnings.filterwarnings("ignore")
        
        #Read input data from spreadsheet
        inputData_supplyInputType = pd.DataFrame(columns=[(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Supply Assumptions', header=None)).iloc[sheet.index[sheet[0] == 'Select format of input of supply assumptions:'][0] + 1, 0]])
        baseSupplyInputAsTimeSeries = inputData_supplyInputType.columns
        baseSupplyInputAsTimeSeries = baseSupplyInputAsTimeSeries[0]
        
        swpCVPSupplyDataInput = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Supply Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Supply Assumptions', header=None), next(i for i in sheet.index if i > sheet.index[sheet[0] == 'State Water Project and Central Valley Project Supplies'][0] and str(sheet.iloc[i, 0]).strip() == 'Year'))[1], nrows=sheet.dropna(how='all').index[-1] - next(i for i in sheet.index if i > sheet.index[sheet[0] == 'State Water Project and Central Valley Project Supplies'][0] and str(sheet.iloc[i, 0]).strip() == 'Year') + 1, usecols=range(sheet.iloc[next(i for i in sheet.index if i > sheet.index[sheet[0] == 'State Water Project and Central Valley Project Supplies'][0] and str(sheet.iloc[i, 0]).strip() == 'Year')].last_valid_index() + 1))
        self.swpCVPSupply = swpCVPSupplyDataInput


        if baseSupplyInputAsTimeSeries == "Use time series input data":
            self.totalLocalSupply = pd.DataFrame(index=range(len(globalAssumptions.historicHydrologyYears)))
            self.groundwaterLocalSupply = pd.DataFrame(index=range(len(globalAssumptions.historicHydrologyYears)))

            # Read in and set local base supplies timeseries dataframes
            sheets = ['supplyTimeSeriesInput_surface', 
                      'supplyTimeSeries_groundwater', 
                      'supplyTimeSeries_desalination', 
                      'supplyTimeSeries_recycled', 
                      'supplyTimeSeries_potableReuse', 
                      'supplyTimeSeries_potableReuse', 
                      'supplyTimeSeries_other']
            for sheet in sheets:
                 data = pd.read_excel(inputDataLocations.inputDataFile, sheet_name=sheet, header=(temp := pd.read_excel(inputDataLocations.inputDataFile, sheet_name=sheet, header=None), next(i for i in temp.index if str(temp.iloc[i, 0]).strip() == 'Year'))[1])
                 if self.totalLocalSupply.empty:
                      self.totalLocalSupply = data
                 else:
                      self.totalLocalSupply += data
                 
                 if sheet == 'supplyTimeSeries_groundwater':
                      self.groundwaterLocalSupply = data
            
            self.totalLocalSupply['Year'] = globalAssumptions.historicHydrologyYears 

        else: # Read in data by year type

            # Initiate Total Local Supply and groundwater local supply time series variables
            self.totalLocalSupply = {'Year': globalAssumptions.historicHydrologyYears}
            self.groundwaterLocalSupply = {'Year': globalAssumptions.historicHydrologyYears}

            localSuppliesByType = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Supply Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Supply Assumptions', header=None), next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Local and Regional Supply Scenarios'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'))[1], nrows=sheet.index[sheet[0] == 'State Water Project and Central Valley Project Supplies'][0] - next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Local and Regional Supply Scenarios'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable') - 1, usecols='A:H')
            pd.DataFrame(localSuppliesByType.set_index('Contractor', inplace = True))
            

            # Set up local supply dataframe for Normal Year Types
            normalYearSupplies = ['Surface for Normal or Better Years (acre-feet/year)',
                                  'Groundwater for Normal or Better Years (acre-feet/year)',
                                  'Recycled for Normal or Better Years (acre-feet/year)',
                                  'Potable Reuse for Normal or Better Years (acre-feet/year)',
                                  'Desalination for Normal or Better Years (acre-feet/year)',
                                  'Long-term Contractual Transfers and Exchanges Supply for Normal or Better Years (acre-feet/year)',
                                  'Other Supply Types for Normal or Better Years (acre-feet/year)']
            
            groundwaterSupplyNormalYear = localSuppliesByType[localSuppliesByType['Variable'] == 'Groundwater for Normal or Better Years (acre-feet/year)']

            filteredNormalYearSupplies = localSuppliesByType[localSuppliesByType['Variable'].isin(normalYearSupplies)]
            self.totalLocalSupplyNormalYear =  filteredNormalYearSupplies[int(globalAssumptions.futureYear)].groupby(['Contractor']).sum() #surfaceSupplyNormalYear + groundwaterSupplyNormalYear + recycleSupplyNormalYear + potableReuseSupplyNormalYear +desalinationSupplyNormalYear + exchangesSupplyNormalYear + otherSupplyNormalYear
            groundwaterSupplyNormalYear.drop('Variable', axis=1, inplace=True)

            # Set up local supply dataframe for Multi-Dry Year Types
            multiDryYearSupplies = ['Surface for Multiple Dry Years (acre-feet/year)',
                                     'Groundwater for Multiple Dry Years (acre-feet/year)',
                                     'Recycled for Multiple Dry Years (acre-feet/year)',
                                     'Potable Reuse for Multiple Dry Years (acre-feet/year)',
                                     'Desalination for Multiple Dry Years (acre-feet/year)',
                                     'Long-term Contractual Transfers and Exchanges Supply for Multi-Dry Years (acre-feet/year)',
                                     'Other Supply Types for Multiple Dry Years (acre-feet/year)']

            groundwaterSupplyMultiDryYear = localSuppliesByType[localSuppliesByType['Variable'] == 'Groundwater for Multiple Dry Years (acre-feet/year)']

            filteredMultiDryYearSupplies = localSuppliesByType[localSuppliesByType['Variable'].isin(multiDryYearSupplies)]
            self.totalLocalSupplyMultiDryYear =  filteredMultiDryYearSupplies[int(globalAssumptions.futureYear)].groupby(['Contractor']).sum()
            groundwaterSupplyMultiDryYear.drop('Variable', axis=1, inplace=True)


            for contractor in globalAssumptions.contractorsList:
                self.contractorYearType = globalAssumptions.UWMPhydrologicYearType[contractor]
                totalLocalSupply = []
                groundwaterLocalSupply = []

                # Create time series based on local contractor hydrologic year type
                for i in range(len(globalAssumptions.historicHydrologyYears)):
                    if self.contractorYearType[i] == "NB": #Normal or Better
                        totalLocalSupply.append(self.totalLocalSupplyNormalYear.loc[contractor])
                        groundwaterLocalSupply.append(groundwaterSupplyNormalYear.loc[contractor][int(globalAssumptions.futureYear)])
                    elif self.contractorYearType[i] == "MD": #Multi-Dry
                            totalLocalSupply.append(self.totalLocalSupplyMultiDryYear.loc[contractor])
                            groundwaterLocalSupply.append(groundwaterSupplyMultiDryYear.loc[contractor][int(globalAssumptions.futureYear)])
                self.totalLocalSupply[contractor] = totalLocalSupply
                self.groundwaterLocalSupply[contractor] = groundwaterLocalSupply

            self.totalLocalSupply = pd.DataFrame(self.totalLocalSupply)
            self.groundwaterLocalSupply = pd.DataFrame(self.groundwaterLocalSupply)
