import sys
import requests
import pandas as pd
import numpy as np
from io import BytesIO
from datetime import datetime
from middle.utils import setup_logger, Constants, get_auth_header # noqa: E402

logger = setup_logger()
constants = Constants()

from pathlib import Path
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent
sys.path.insert(0, str(project_root))

class DadosHidraulicosPorSubsistema:
    
    def __init__(self):
        self.read_ear_data = ReadDadosEarPorSubsistema()
        self.read_ena_data = ReadDadosEnaPorSubsistema()
        logger.info("Initialized DadosHidraulicosPorSubsistema")
    
    def run_workflow(self, year: int = datetime.now().year) -> None:
        logger.info("Starting workflow for hydraulic data processing, year: %d", year)
        try:
            logger.info("Initiating EAR data processing for year %d", year)
            self.read_ear_data.run_process(year=year)
            logger.info("Completed EAR data processing for year %d", year)
            
            logger.info("Initiating ENA data processing for year %d", year)
            self.read_ena_data.run_process(year=year)
            logger.info("Completed ENA data processing for year %d", year)
            
            logger.info("Workflow completed successfully for year %d", year)
        except Exception as e:
            logger.error("Workflow failed for year %d: %s", year, str(e), exc_info=True)
            raise


class ReadDadosEarPorSubsistema:
    
    def __init__(self):
        self.url_post = constants.POST_DADOS_HIDRAULICOS_SUBSISTEMA
        logger.info("Initialized ReadDadosEarPorSubsistema with POST URL: %s", self.url_post)
    
    def run_process(self, year: int) -> None:
        logger.info("Starting EAR data processing for year: %d", year)
        url = f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{year}.csv"
        logger.debug("Fetching EAR data from URL: %s", url)
                
        try:
            logger.info("Loading CSV data for year %d", year)
            df_data = pd.read_csv(url, sep=';')
            logger.info("Successfully loaded EAR data: %d rows, columns: %s", len(df_data), list(df_data.columns))
            
            if df_data.empty:
                logger.warning("EAR data for year %d is empty", year)
            
            logger.debug("Renaming columns for EAR data")
            df_data = df_data.rename(columns=self.map_columns())
            logger.debug("Converted date column 'data_referente' to YYYY-MM-DD format")
            df_data['data_referente'] = pd.to_datetime(df_data['data_referente']).dt.strftime('%Y-%m-%d')
            logger.debug("Replacing NaN and infinite values with None")
            df_data.replace({np.nan: None, np.inf: None, -np.inf: None}, inplace=True)
            logger.debug("Sample of processed EAR data: %s", df_data.head(1).to_dict('records'))
            
            logger.info("Initiating database post for %d rows of EAR data", len(df_data))
            self.post_data_to_database(df_data)
            logger.info("Successfully processed and posted EAR data for year %d", year)
        except Exception as e:
            logger.error("Failed to process EAR data for year %d: %s", year, str(e), exc_info=True)
            raise
              
    def map_columns(self) -> dict:
        MAP_COLUMNS = {
            "id_subsistema": "cd_subsistema",
            "nom_subsistema": "nome_subsistema",
            "ear_data": "data_referente",
            "ear_max_subsistema": "ear_max",
            "ear_verif_subsistema_mwmes": "ear_mwmes",
            "ear_verif_subsistema_percentual": "ear_percentual"
        }
        logger.debug("Column mapping for EAR data: %s", MAP_COLUMNS)
        return MAP_COLUMNS
    
    def post_data_to_database(self, data_in: pd.DataFrame) -> None:
        logger.info("Posting %d rows of EAR data to database at %s", len(data_in), self.url_post)
        try:
            logger.debug("Preparing data for POST request")
            payload: list[dict] = data_in.to_dict('records')
            logger.debug("Sending POST request to %s with %d records", self.url_post, len(payload))
            res: requests.Response = requests.post(
                self.url_post,
                json=payload,
                headers=get_auth_header()
            )
            logger.debug("Received POST response with status code: %d", res.status_code)
            
            if res.status_code != 200:
                logger.error("Failed to post EAR data to database: status %d, response: %s",
                            res.status_code, res.text)
                res.raise_for_status()
            logger.info("Successfully posted %d rows of EAR data to database, response status: %d",
                        len(data_in), res.status_code)
        except Exception as e:
            logger.error("Failed to post EAR data to database: %s", str(e), exc_info=True)
            raise


class ReadDadosEnaPorSubsistema:
    
    def __init__(self):
        self.url_post = constants.POST_DADOS_HIDRAULICOS_SUBSISTEMA
        logger.info("Initialized ReadDadosEnaPorSubsistema with POST URL: %s", self.url_post)
    
    def run_process(self, year: int) -> None:
        logger.info("Starting ENA data processing for year: %d", year)
        url: str = f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_subsistema_di/ENA_DIARIO_SUBSISTEMA_{year}.xlsx"
        logger.debug("Constructed URL for ENA data: %s", url)
        
        try:
            logger.info("Fetching Excel data for year %d", year)
            response: requests.Response = requests.get(url)
            logger.debug("Received response with status code: %d", response.status_code)
            
            if response.status_code == 200:
                logger.info("Successfully fetched ENA Excel data for year %d", year)
                excel_data: BytesIO = BytesIO(response.content)
                logger.debug("Reading Excel data into DataFrame")
                df_data: pd.DataFrame = pd.read_excel(excel_data, engine='openpyxl')
                logger.info("Loaded ENA data with %d rows and columns: %s", len(df_data), list(df_data.columns))
                
                if df_data.empty:
                    logger.warning("ENA data for year %d is empty", year)
                
                logger.debug("Renaming columns for ENA data")
                df_data = df_data.rename(columns=self.map_columns())
                logger.debug("Converted date column 'data_referente' to YYYY-MM-DD format")
                df_data['data_referente'] = pd.to_datetime(df_data['data_referente']).dt.strftime('%Y-%m-%d')
                logger.debug("Replacing NaN and infinite values with None")
                df_data.replace({np.nan: None, np.inf: None, -np.inf: None}, inplace=True)
                logger.debug("Sample of processed ENA data: %s", df_data.head(1).to_dict('records'))
                
                logger.info("Initiating database post for %d rows of ENA data", len(df_data))
                self.post_data_to_database(df_data)
                logger.info("Successfully processed and posted ENA data for year %d", year)
            else:
                logger.error("Failed to fetch ENA data for year %d: status %d, response: %s",
                            year, response.status_code, response.text)
                raise Exception(f"Failed to fetch ENA data: status {response.status_code}")
                
        except Exception as e:
            logger.error("Error processing ENA data for year %d: %s", year, str(e), exc_info=True)
            raise
              
    def map_columns(self) -> dict:
        MAP_COLUMNS = {
            "id_subsistema": "cd_subsistema",
            "nom_subsistema": "nome_subsistema",
            "ena_data": "data_referente",
            "ena_bruta_regiao_mwmed": "ena_mwmed",
            "ena_bruta_regiao_percentualmlt": "ena_percentual_mlt",
            "ena_armazenavel_regiao_mwmed": "ena_armazenavel_mwmed",
            "ena_armazenavel_regiao_percentualmlt": "ena_armazenavel_percentual_mlt"
        }
        logger.debug("Column mapping for ENA data: %s", MAP_COLUMNS)
        return MAP_COLUMNS
    
    def post_data_to_database(self, data_in: pd.DataFrame) -> None:
        logger.info("Posting %d rows of ENA data to database at %s", len(data_in), self.url_post)
        try:
            logger.debug("Preparing data for POST request")
            payload: list[dict] = data_in.to_dict('records')
            logger.debug("Sending POST request to %s with %d records", self.url_post, len(payload))
            res: requests.Response = requests.post(
                self.url_post,
                json=payload,
                headers=get_auth_header()
            )
            logger.debug("Received POST response with status code: %d", res.status_code)
            
            if res.status_code != 200:
                logger.error("Failed to post ENA data to database: status %d, response: %s",
                            res.status_code, res.text)
                res.raise_for_status()
            logger.info("Successfully posted %d rows of ENA data to database, response status: %d",
                        len(data_in), res.status_code)
        except Exception as e:
            logger.error("Failed to post ENA data to database: %s", str(e), exc_info=True)
            raise
     
if __name__ == '__main__':
    pass
    """try:
        logger.info("Starting script execution")
        dados: DadosHidraulicosPorSubsistema = DadosHidraulicosPorSubsistema()
        for ano in range(2000,2026):
            dados.run_workflow(year = ano)
        logger.info("Script execution completed successfully")
    except Exception as e:
        logger.error("Script execution failed: %s", str(e), exc_info=True)
        raise"""