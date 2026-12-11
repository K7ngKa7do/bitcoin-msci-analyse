-- Datenbank Bitcoin im Weltaktienportfolio (SQLite)
DROP TABLE IF EXISTS bitcoin_kurs;
DROP TABLE IF EXISTS etf_nav;
DROP TABLE IF EXISTS wechselkurs;

CREATE TABLE bitcoin_kurs (
  datum           TEXT    NOT NULL,
  open            REAL    NOT NULL,
  high            REAL    NOT NULL,
  low             REAL    NOT NULL,
  close           REAL    NOT NULL,
  volume          REAL    NOT NULL,
  quote_volume    REAL    NOT NULL,
  trades          INTEGER NOT NULL,
  taker_buy_base  REAL    NOT NULL,
  taker_buy_quote REAL    NOT NULL,
  CONSTRAINT pk_bitcoin_kurs PRIMARY KEY (datum),
  CONSTRAINT ch_bitcoin_datum CHECK (datum GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  CONSTRAINT ch_bitcoin_preis CHECK (open > 0 AND high > 0 AND low > 0 AND close > 0),
  CONSTRAINT ch_bitcoin_logik CHECK (low <= high AND low <= open AND low <= close AND open <= high AND close <= high),
  CONSTRAINT ch_bitcoin_nichtneg CHECK (volume >= 0 AND quote_volume >= 0 AND trades >= 0)
);

CREATE TABLE etf_nav (
  datum   TEXT NOT NULL,
  nav_usd REAL NOT NULL,
  CONSTRAINT pk_etf_nav PRIMARY KEY (datum),
  CONSTRAINT ch_etf_datum CHECK (datum GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  CONSTRAINT ch_etf_preis CHECK (nav_usd > 0)
);

CREATE TABLE wechselkurs (
  datum      TEXT NOT NULL,
  usd_je_eur REAL NOT NULL,
  CONSTRAINT pk_wechselkurs PRIMARY KEY (datum),
  CONSTRAINT ch_wechselkurs_datum CHECK (datum GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  CONSTRAINT ch_wechselkurs_preis CHECK (usd_je_eur > 0)
);