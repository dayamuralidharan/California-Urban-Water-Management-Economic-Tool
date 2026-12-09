import pandas as pd
from src.modelLogic.modelUtilities import lookupCorrespondingValue

class SystemOperationsAssumptions:
    def __init__(self, globalAssumptions, inputDataLocations):

        self.excessWaterSwitchData = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=None), start := next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Excess Project Supply Management Strategy'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'), hdr := start)[1], nrows=next(i for i in sheet.index if i > start and str(sheet.iloc[i, 0]).strip() == 'Surface Carryover Storage Operations') - start - 1, usecols=range(sheet.iloc[hdr].last_valid_index() + 1))
        self.storageData = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=None), start := next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Surface Carryover Storage Operations'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'), hdr := start)[1], nrows=next(i for i in sheet.index if i > start and str(sheet.iloc[i, 0]).strip() == 'Storage Hedging Strategy') - start - 1, usecols=range(sheet.iloc[hdr].last_valid_index() + 1))
        self.storageHedgingStrategyData = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=None), start := next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Storage Hedging Strategy'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'), hdr := start)[1], nrows=next(i for i in sheet.index if i > start and str(sheet.iloc[i, 0]).strip() == 'Storage Operations Costs') - start - 1, usecols=range(sheet.iloc[hdr].last_valid_index() + 1))
        storageOperationsCosts = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=None), start := next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Storage Operations Costs'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'), hdr := start)[1], nrows=next(i for i in sheet.index if i > start and str(sheet.iloc[i, 0]).strip() == 'Delivery Costs') - start - 1, usecols=range(sheet.iloc[hdr].last_valid_index() + 1))
        deliveryCostData = pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=(sheet := pd.read_excel(inputDataLocations.inputDataFile, sheet_name='System Operations Assumptions', header=None), start := next(i for i in sheet.index if i > sheet.index[sheet[0] == 'Delivery Costs'][0] and str(sheet.iloc[i, 0]).strip() == 'Variable'), hdr := start)[1], nrows=sheet.dropna(how='all').index[-1] - start, usecols=range(sheet.iloc[hdr].last_valid_index() + 1))

    
        # Set 'Contractor' column as index
        self.storageData.set_index('Contractor', inplace=True)
        self.excessWaterSwitchData.set_index('Contractor', inplace=True)
        self.storageHedgingStrategyData.set_index('Contractor', inplace=True)
        storageOperationsCosts.set_index('Contractor', inplace=True)
        deliveryCostData.set_index('Contractor', inplace=True)


        self.groundwaterBankPutUnitCost = storageOperationsCosts.loc[storageOperationsCosts['Variable'] == "Groundwater bank put cost ($/acre-feet)"]
        self.groundwaterBankTakeUnitCost = storageOperationsCosts.loc[storageOperationsCosts['Variable'] == "Groundwater bank take cost ($/acre-feet)"]
        self.swpCVPDeliveryUnitCost = deliveryCostData.loc[deliveryCostData['Variable'] == "SWP or CVP Delivery Costs ($/acre-foot)"]
        groundwaterPumpingUnitCostNormalOrBetterYears = deliveryCostData.loc[deliveryCostData['Variable'] == "Groundwater Pumping (Normal or Better Year Types, $/acre-foot)"]
        groundwaterPumpingUnitCostMultiDryYears = deliveryCostData.loc[deliveryCostData['Variable'] == "Groundwater Pumping (Multi-Dry Year Types, $/acre-foot)"]
        self.swpCVPDeliveryUnitCost = deliveryCostData.loc[deliveryCostData['Variable'] == "SWP or CVP Delivery Costs ($/acre-foot)"]
        self.waterTreatmentUnitCost = deliveryCostData.loc[deliveryCostData['Variable'] == "Cost of M&I potable water treatment ($/acre-foot)"]
        self.distributionUnitCost = deliveryCostData.loc[deliveryCostData['Variable'] == "Cost of M&I Distribution ($/acre-foot)"]
        self.wastewaterTreatmentUnitCost = deliveryCostData.loc[deliveryCostData['Variable'] == "Wastewater Treatment Cost ($/acre-foot)"]
        self.wastewaterTreatmentFraction = deliveryCostData.loc[deliveryCostData['Variable'] == "Fraction of wastewater treated (%)"]

        # Set up groundwater pumping cost time series based on hydrologic year type.
        #TODO: This can probably be abstracted to a function, duplicated in other "read..." files
        self.groundwaterPumpingUnitCost = {'Year': globalAssumptions.historicHydrologyYears}

        for contractor in globalAssumptions.contractorsList:
            contractorYearType = globalAssumptions.UWMPhydrologicYearType[contractor]
            contractorGroundwaterPumpingUnitCost = []

            for i in range(len(globalAssumptions.historicHydrologyYears)):
                if contractorYearType[i] == "NB": #Normal or Better
                    contractorGroundwaterPumpingUnitCost.append(groundwaterPumpingUnitCostNormalOrBetterYears.loc[contractor][int(globalAssumptions.futureYear)])
                # elif contractorYearType[i] == "SD": #Single Dry
                #         contractorGroundwaterPumpingUnitCost.append(groundwaterPumpingUnitCostSingleDryOrBetterYears.loc[contractor][int(globalAssumptions.futureYear)])
                elif contractorYearType[i] == "MD": #Multi-Dry
                        contractorGroundwaterPumpingUnitCost.append(groundwaterPumpingUnitCostMultiDryYears.loc[contractor][int(globalAssumptions.futureYear)])
            self.groundwaterPumpingUnitCost[contractor] = contractorGroundwaterPumpingUnitCost

        self.groundwaterPumpingUnitCost = pd.DataFrame(self.groundwaterPumpingUnitCost)
