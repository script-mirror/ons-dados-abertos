import sys
import requests
import pandas as pd
from io import BytesIO
from datetime import datetime
from typing import Dict
import numpy as np
from middle.utils import setup_logger, Constants, get_auth_header # noqa: E402
logger = setup_logger()
constants = Constants()

from pathlib import Path
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent
sys.path.insert(0, str(project_root))

class DadosHidraulicosPorReservatorio:
    
    def __init__(self) -> None:
        logger.info("Initialized DadosHidraulicosPorReservatorio")
        self.url_post = constants.POST_DADOS_HIDRAULICOS_UHE
    def run_workflow(self, year: int = datetime.now().year) -> None:
        logger.info("Starting workflow for year: %s", year)
        try:
            logger.debug("Calling read_data.run_process with year: %s", year)
            self.run_process(year)
            logger.info("Workflow completed successfully for year: %s", year)
        except Exception as e:
            logger.error("Workflow failed: %s", str(e), exc_info=True)
            raise

    def run_process(self, year: int) -> None:
        logger.info("Starting data processing for year: %s", year)
        url: str = f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/dados_hidrologicos_di/DADOS_HIDROLOGICOS_RES_{year}.xlsx"
        logger.debug("Constructed URL: %s", url)
        
        try:
            logger.info("Sending GET request to fetch Excel data")
            response: requests.Response = requests.get(url)
            logger.debug("Received response with status code: %d", response.status_code)
            
            if response.status_code == 200:
                logger.info("Successfully fetched Excel data")
                excel_data: BytesIO = BytesIO(response.content)
                logger.debug("Reading Excel data into DataFrame")
                df_data: pd.DataFrame = pd.read_excel(excel_data, engine='openpyxl')
                logger.info("Excel data loaded, rows: %d, columns: %s", len(df_data), list(df_data.columns))
                
                logger.debug("Mapping columns")
                df_data = df_data.rename(columns=self.map_culumns())
                logger.info("Columns mapped, new columns: %s", list(df_data.columns))
                
                logger.debug("Posting data to database")
                df_data['data_referente'] = pd.to_datetime(df_data['data_referente']).dt.strftime('%Y-%m-%d')
                df_data = df_data.dropna(subset=['cd_usina'])
                df_data.replace({np.nan: None, np.inf: None, -np.inf: None}, inplace=True)
                self.post_data_to_database(df_data)
                logger.info("Data processing completed successfully for year: %s", year)
            else:
                logger.error("Failed to fetch data, status code: %d", response.status_code)
                print(f"Erro na requisição: {response.status_code}")
                raise requests.exceptions.HTTPError(f"Request failed with status {response.status_code}")
                
        except Exception as e:
            logger.error("Error in data processing: %s", str(e), exc_info=True)
            raise
    
    def map_culumns(self) -> Dict[str, str]:
        logger.debug("Defining column mappings")
        MAP_COLUMNS: Dict[str, str] = {
            "id_subsistema": "cd_subsistema",
            "nom_subsistema": "nome_subsistema",
            "tip_reservatorio": "tipo_reservatorio",
            "nom_bacia": "nome_bacia",
            "nom_ree": "nome_ree",
            "id_reservatorio": "cd_reservatorio",
            "nom_reservatorio": "nome_reservatorio",
            "num_ordemcs": "ordem_cascata",
            "cod_usina": "cd_usina",
            "din_instante": "data_referente",
            "val_nivelmontante": "nivel_montante",
            "val_niveljusante": "nivel_jusante",
            "val_volumeutilcon": "volume",
            "val_vazaoafluente": "vazao_afluente",
            "val_vazaoturbinada": "vazao_turbinada",
            "val_vazaovertida": "vazao_vertida",
            "val_vazaooutrasestruturas": "vazao_outras_estruturas",
            "val_vazaodefluente": "vazao_defluente",
            "val_vazaotransferida": "vazao_transferida",
            "val_vazaonatural": "vazao_natural",
            "val_vazaoartificial": "vazao_artificial",
            "val_vazaoincremental": "vazao_incremental",
            "val_vazaoevaporacaoliquida": "vazao_evaporacao",
            "val_vazaousoconsuntivo": "vazao_uso_consuntivo",
            "val_vazaoincrementalbruta": "vazao_incremental_bruta"
        }
        logger.debug("Column mappings defined: %s", MAP_COLUMNS)
        return MAP_COLUMNS
    
    def post_data_to_database(self, data_in: pd.DataFrame) -> None:
        logger.info("Posting data to database, rows: %d", len(data_in))
        try:
            logger.debug("Preparing data for POST request")
            payload: list[dict] = data_in.to_dict('records')
            logger.debug("Sending POST request to %s", self.url_post)
            res: requests.Response = requests.post(
                self.url_post,
                json=payload,
                headers=get_auth_header()
            )
            logger.debug("Received POST response with status code: %d", res.status_code)
            
            if res.status_code != 200:
                logger.error("Failed to post data to database: status %d, response: %s",
                           res.status_code, res.text)
                res.raise_for_status()
            logger.info("Successfully posted data to database, response status: %d", res.status_code)
            
        except Exception as e:
            logger.error("Failed to post data to database: %s", str(e), exc_info=True)
            raise
    
if __name__ == '__main__':
    pass
    """try:
        logger.info("Starting script execution")
        dados: DadosHidraulicosPorReservatorio = DadosHidraulicosPorReservatorio()
        for ano in range(2000,2026):
            dados.run_workflow(year = ano)
        logger.info("Script execution completed successfully")
    except Exception as e:
        logger.error("Script execution failed: %s", str(e), exc_info=True)
        raise"""