import pandas as pd

class DemandAssumptions:
    def __init__(self, globalAssumptions, inputDataLocations):
        futureYear = int(globalAssumptions.futureYear)
        inputData_demandInputType = pd.DataFrame(columns=[pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None).iloc[pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None).loc[lambda df: df[0] == 'Select which demand assumptions to apply:'].index[0] + 1, 0]])
        inputData_totalDemands = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None), next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Total Demand Scenarios'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'))[1], nrows=sheet.index[sheet[0] == 'ETAW Adjustment Factors'][0] - next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Total Demand Scenarios'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable') - 1, usecols='A:H')
        inputData_useByType = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None), next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Demand By Use Type'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'))[1], nrows=sheet.index[sheet[0] == 'Planned Long-term Conservation'][0] - next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Demand By Use Type'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable') - 1, usecols='A:H')
        inputData_plannedConservation = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None), next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Planned Long-term Conservation'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'))[1], nrows=next(i for i in range(next(j for j in sheet.index if j > sheet.index[sheet[0] == 'Planned Long-term Conservation'][0] and str(sheet.iloc[j, 0]).strip() == 'Variable') + 1, len(sheet)) if pd.isna(sheet.iloc[i, 0])) - next(j for j in sheet.index if j > sheet.index[sheet[0] == 'Planned Long-term Conservation'][0] and str(sheet.iloc[j, 0]).strip() == 'Variable') - 1, usecols='A:H')
        inputData_ETAWAdjustments = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='Demand Assumptions', header=None), next(i + 1 for i in sheet.index[:-1] if sheet.iloc[i, 0] == 'ETAW Adjustment Factors' and sheet.iloc[i + 1, 0] == 'Year'))[1], nrows=sheet.index[sheet[0] == 'Demand By Use Type'][0] - (next(i + 1 for i in sheet.index[:-1] if sheet.iloc[i, 0] == 'ETAW Adjustment Factors' and sheet.iloc[i + 1, 0] == 'Year')) - 1)

        demandsData = inputData_totalDemands
        useByTypeData = inputData_useByType
        self.plannedLongTermConservation = inputData_plannedConservation
        ETAWAdjustments = inputData_ETAWAdjustments.set_index('Year')
        
        demandsData.set_index('Contractor', inplace = True)
        useByTypeData.set_index('Contractor', inplace = True)

        # Initialize variable as a time series
        self.totalDemands = {'Year': globalAssumptions.historicHydrologyYears}
        totalDemandInputDataType = inputData_demandInputType.columns
        totalDemandInputDataType = totalDemandInputDataType[0]

        # Set up total demand time series based on hydrologic year type.
        for contractor in globalAssumptions.contractorsList:
            contractorYearType = globalAssumptions.reclassYearType[contractor]
            totalDemandsInput = demandsData.loc[contractor]
            totalDemandsInput = totalDemandsInput[['Variable', futureYear]]
            contractorDemands = []
            
            mapYearType = {
                # Apply normal or better UWMP data to years characterized as "NB" in the readGlobalAssumptions.py file
                # Apply the maximum demands to years characterized as "MD" in the readGlobalAssumptions.py file
                # Sometimes contractors report lower demands for multi-dry year categories than normal or better, accounting for conservation measures already, we want to take the maximum of the demand assumptions so we don't double count conservation actions
                'NB': 'Normal or Better Demands (AFY)',
                'MD': 'Maximum Demands (AFY)',
            }
            if totalDemandInputDataType == "Use ETAW adjusted input data":
                for i, Year in enumerate(globalAssumptions.historicHydrologyYears):
                    contractorDemands.append(
                        ETAWAdjustments[contractor][Year] *
                        totalDemandsInput[totalDemandsInput['Variable'] == mapYearType['NB']][futureYear].values[0]
                    )
            elif totalDemandInputDataType == "Use input data by year type":
                for i in range(len(globalAssumptions.historicHydrologyYears)):
                    contractorDemands.append(
                        totalDemandsInput[totalDemandsInput['Variable'] == mapYearType[contractorYearType[i]]][futureYear].values[0]
                    )
            self.totalDemands[contractor] = contractorDemands

        self.totalDemands = pd.DataFrame(self.totalDemands)
        
        # Set up Use by Type variables and Interior/Exterior Use by Type Variables
        self.singleFamilyUse = useByTypeData[useByTypeData['Variable'] == 'Single Family Residential Use (AFY)'][futureYear]
        self.multiFamilyUse = useByTypeData[useByTypeData['Variable'] == 'Multi-Family Residential Use (AFY)'][futureYear]
        self.industrialUse = useByTypeData[useByTypeData['Variable'] == 'Industrial Use (AFY)'][futureYear]
        self.commAndGovUse = useByTypeData[useByTypeData['Variable'] == 'Commercial and Governmental Use (AFY)'][futureYear]
        agUse = useByTypeData[useByTypeData['Variable'] == 'Agricultural Use (AFY)'][futureYear]
        self.landscapeUse = useByTypeData[useByTypeData['Variable'] == 'Landscape Use (AFY)'][futureYear]
        otherUse = useByTypeData[useByTypeData['Variable'] == 'Other Use (AFY)'][futureYear]

        normalYearDemands = demandsData[demandsData['Variable'] == 'Normal or Better Demands (AFY)'][futureYear]
        

        self.singleFamilyUsePortion = self.singleFamilyUse / normalYearDemands
        self.multiFamilyUsePortion = self.multiFamilyUse / normalYearDemands
        self.industrialUsePortion = self.industrialUse / normalYearDemands
        self.commAndGovUsePortion = self.commAndGovUse / normalYearDemands
        self.landscapeUsePortion = self.landscapeUse / normalYearDemands