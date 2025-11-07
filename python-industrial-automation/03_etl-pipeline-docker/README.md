# Industriální ETL pipeline - praktické cvičení (RoboDreams)
- Vytvořte dva Docker kontejnery komunikující přes sdílenou sít v rámci Docker app:
    1) Python skript na ETL proces - zdroj dat CVS
    2) MongoDB kontejner – běžící databázový server - místo pro ukládání dat z CSV
    
## Vytvoření Docker sítě
- vytvoření Docker sítě pro oba kontejnery (umožní komunikaci mezi oběma kontejnery)
- příkaz: `docker network create mongo-etl-net`

## Vytvoření Mongo databáze
- uložiště dat z CSV souboru
**Příkaz:**
`docker run -v ./data:/app/data --network="mongo-etl-net" -d -p 27017:27017 --name "mongo-etl-db" mongo:latest`

    - Spustí kontejner **mongo-etl-db** z obrazu `mongo:latest`  
    - Běží na pozadí (`-d`)  
    - Je připojen do sítě **mongo-etl-net**  
    - Otevírá port **27017** (MongoDB)  
    - Sdílí lokální složku `./data` jako `/app/data` uvnitř kontejneru

## Vytvoření image z Python skriptu
- nejprve vytvoříme vlastní Docker image s názvem **csv_etl_loader** pomocí příkazu  
  `docker build -t csv_etl_loader .` (musí být spuštěn v terminálu VS Code ve chvíli, kdy se nacházíme ve správné cestě — tedy ve složce, kde leží soubor **Dockerfile**)
- proces sestavení načte instrukce z **Dockerfile**, kde je popsáno, jak prostředí vznikne  
  (např. jaká verze Pythonu se použije, jaké knihovny se nainstalují a který skript se spouští)
  - Protože oba kontejnery běží ve stejné Docker síti, stačí v Dockerfile nastavit:
`ENV MONGO_HOST=mongo-etl-db` a není nutné používat žádnou IP adresu — Docker automaticky rozpozná kontejner podle jeho názvu.
- soubor **Dockerfile** by měl být umístěn ve stejné úrovni jako složka **src**, aby bylo možné snadno kopírovat zdrojové soubory do image
- všechny zdrojové skripty a závislosti (např. `csv_etl.py` a `requirements.txt`) jsou umístěny ve složce **src**
- po úspěšném buildu se v seznamu image (`docker images`) objeví nový záznam s názvem **csv_etl_loader**

## Spuštění image
- po úspěšném sestavení image **csv_etl_loader** spustíme kontejner příkazem  
  `docker run --rm --name "elt_script" --network="mongo-etl-net" -v ./data:/app/data csv_etl_loader`
- `--network="mongo-etl-net"` zajistí, že kontejner poběží ve stejné síti jako MongoDB kontejner 

## Kontrola správného načtení dat
- monžnost použít Mongo GUI nástroj Studio 3T 
- kontrola správnost dat
- možnost dotazování




