import logging
from struct import pack
import re
import base64
from pyrogram.file_id import FileId
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import TEXT, ASCENDING
from pymongo.errors import DuplicateKeyError, OperationFailure
from info import USE_CAPTION_FILTER, FILES_DATABASE_URL, SECOND_FILES_DATABASE_URL, DATABASE_NAME, COLLECTION_NAME, MAX_BTN, DATA_DATABASE_URL
import PTN, asyncio
from database.users_chats_db import data_db

logger = logging.getLogger(__name__)

client = AsyncIOMotorClient(FILES_DATABASE_URL)
db = client[DATABASE_NAME]
collection = db[COLLECTION_NAME]

second_client = None
second_db = None
second_collection = None

if SECOND_FILES_DATABASE_URL:
    second_client = AsyncIOMotorClient(SECOND_FILES_DATABASE_URL)
    second_db = second_client[DATABASE_NAME]
    second_collection = second_db[COLLECTION_NAME]

updates_collection = data_db['notified_media']

async def setup_database():
    try:
        await updates_collection.create_index(
            [("title", ASCENDING), ("year", ASCENDING)],
            unique=True,
            name="title_year_unique"
        )
        logger.info("DATA_DATABASE_URL update indexes created/verified.")
    except OperationFailure as e:
        if e.code == 85:  # IndexOptionsConflict
            logger.warning("DATA_DATABASE_URL update index conflict detected. Dropping old indexes and recreating...")
            await updates_collection.drop_indexes() 
            await updates_collection.create_index(
                [("title", ASCENDING), ("year", ASCENDING)],
                unique=True,
                name="title_year_unique"
            )
            logger.info("DATA_DATABASE_URL update indexes recreated successfully.")
        else:
            logger.exception(e)
            exit()

    try:
        await collection.create_index([("file_name", TEXT), ("caption", TEXT)], name="file_name_caption_text")
        logger.info("FILES_DATABASE_URL indexes created/verified.")
    except OperationFailure as e:
        if e.code == 85:  # IndexOptionsConflict
            logger.warning("FILES_DATABASE_URL index conflict detected. Dropping old text indexes and recreating...")
            await collection.drop_indexes() 
            await collection.create_index([("file_name", TEXT), ("caption", TEXT)], name="file_name_caption_text")
            logger.info("FILES_DATABASE_URL indexes recreated successfully.")
        elif 'quota' in str(e).lower():
            if not SECOND_FILES_DATABASE_URL:
                logger.error('Your FILES_DATABASE_URL quota is full, add SECOND_FILES_DATABASE_URL. (Bot will still work for searching)')
            else:
                logger.info('FILES_DATABASE_URL quota is full, relying on SECOND_FILES_DATABASE_URL')
        else:
            logger.exception(e)
            exit() 

    if SECOND_FILES_DATABASE_URL and second_collection is not None:
        try:
            await second_collection.create_index([("file_name", TEXT), ("caption", TEXT)], name="file_name_caption_text")
            logger.info("SECOND_FILES_DATABASE_URL indexes created/verified.")
        except OperationFailure as e:
            if e.code == 85:
                logger.warning("SECOND_FILES_DATABASE_URL index conflict detected. Dropping old text indexes and recreating...")
                await second_collection.drop_indexes()
                await second_collection.create_index([("file_name", TEXT), ("caption", TEXT)], name="file_name_caption_text")
                logger.info("SECOND_FILES_DATABASE_URL indexes recreated successfully.")
            else:
                logger.exception(e)
                exit()


async def second_db_count_documents():
    if second_collection is None:
        return 0
    return await second_collection.count_documents({})

async def db_count_documents():
    return await collection.count_documents({})


async def trigger_update_if_new(title, year):
    if not title:
        return
    normalized_title = str(title).strip().lower()
    try:
        await updates_collection.insert_one({
            "title": normalized_title, 
            "year": year
        })
        from utils import send_update
        asyncio.create_task(send_update(title, year))
    except DuplicateKeyError:
        pass


def extract_audio_from_caption(caption: str) -> str:
    if not caption:
        return ""
    # Match line starting with 🔊 (e.g. "🔊 English" or "🔊 Hindi, Korean, Tamil, Telugu")
    match = re.search(r"🔊\s*(?:Audio\s*[:\-]?\s*)?([^\n\r]+)", caption, re.IGNORECASE)
    if not match:
        # Fallback for plain "Audio: ..." line without emoji
        match = re.search(r"(?:^|\n)\s*Audio\s*[:\-]\s*([^\n\r]+)", caption, re.IGNORECASE)
    if not match:
        return ""
    audio = match.group(1).strip(" :|-")
    audio = re.sub(r"\s+", " ", audio).strip()
    return audio


async def save_file(media):
    file_id = unpack_new_file_id(media.file_id)
    raw_name = str(media.file_name) if media.file_name else ""
    raw_caption = str(media.caption) if media.caption else ""
    file_name = re.sub(r"@\w+|(_|\-|\.|\+)", " ", raw_name)
    file_caption = re.sub(r"@\w+|(_|\-|\.|\+)", " ", raw_caption) if raw_caption else ""
    audio = extract_audio_from_caption(raw_caption)
    
    document = {
        '_id': file_id,
        'file_name': file_name,
        'file_size': media.file_size,
        'caption': file_caption,
        'audio': audio
    }
    
    try:
        data = PTN.parse(file_name) or {}
    except Exception:
        data = {}
    title = data.get('title')
    year = data.get('year')
    
    try:
        await collection.insert_one(document)
        logger.info(f'Saved - {file_name}')
        
        await trigger_update_if_new(title, year)
        return 'suc'
        
    except DuplicateKeyError:
        logger.warning(f'Already Saved - {file_name}')
        return 'dup'
        
    except OperationFailure:
        if SECOND_FILES_DATABASE_URL and second_collection is not None:
            try:
                await second_collection.insert_one(document)
                logger.info(f'Saved to 2nd db - {file_name}')
                
                await trigger_update_if_new(title, year)
                return 'suc'
                
            except DuplicateKeyError:
                logger.warning(f'Already Saved in 2nd db - {file_name}')
                return 'dup'
        else:
            logger.error('Your FILES_DATABASE_URL is full, add SECOND_FILES_DATABASE_URL')
            return 'err'


# Filenames in the database have separators (_ . + -) replaced with spaces,
# while user queries often contain the original separators (e.g. "Movie.S01E01.1080p").
SEP_PATTERN = r"[\s\.\+\-_]*"
SEARCH_FIELDS = ("file_name", "audio")
if USE_CAPTION_FILTER:
    SEARCH_FIELDS += ("caption",)


def _escape_flexible(text):
    """Escape literal text while allowing any filename separator between words/tokens."""
    parts = [re.escape(part) for part in re.split(r"[\s\.\+\-_]+", str(text).strip()) if part]
    return SEP_PATTERN.join(parts) if parts else ""


def _build_title_pattern(title):
    words = [re.escape(word) for word in re.split(r"[\s\.\+\-_]+", str(title).strip()) if word]
    if not words:
        return ""
    # Single word: allow substring matches (avoids \b failures on numbers/abbreviations).
    if len(words) == 1:
        return words[0]
    return SEP_PATTERN.join(words)


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _metadata_conditions(parsed):
    conditions = []

    for year in _as_list(parsed.get("year")):
        conditions.append({"$regex": rf"\b{re.escape(str(year))}\b", "$options": "i"})

    for season in _as_list(parsed.get("season")):
        # Matches "S1", "S01", "Season 1", "S01E01", "S01 E01", "1x01"
        conditions.append({
            "$regex": rf"(?<![a-z0-9])(?:s|season){SEP_PATTERN}0?{re.escape(str(season))}(?![0-9])",
            "$options": "i"
        })

    for episode in _as_list(parsed.get("episode")):
        # Matches "E01", "Ep 1", "Episode 1", "S01E01", "1x01"
        conditions.append({
            "$regex": rf"(?<![a-z])(?:e|ep|episode){SEP_PATTERN}0?{re.escape(str(episode))}(?![0-9])",
            "$options": "i"
        })

    # Codec is intentionally omitted: PTN normalizes "x264" to "H.264", which
    # would never match normalized filenames and cause false "no results".
    for key in ("language", "resolution", "quality"):
        for val in _as_list(parsed.get(key)):
            escaped = _escape_flexible(val)
            if escaped:
                conditions.append({"$regex": rf"\b{escaped}\b", "$options": "i"})

    return conditions


def _field_or(cond):
    return {"$or": [{field: cond} for field in SEARCH_FIELDS]}


def _dedupe_docs(docs):
    seen = set()
    unique = []
    for doc in docs:
        doc_id = doc.get("_id")
        if doc_id in seen:
            continue
        seen.add(doc_id)
        unique.append(doc)
    return unique


async def _fetch_docs(search_filter, limit):
    docs = []
    collections = [collection]
    if second_collection is not None:
        collections.append(second_collection)
    for coll in collections:
        try:
            cursor = coll.find(search_filter)
            docs.extend(await cursor.to_list(length=limit))
        except Exception as e:
            logger.warning(f"Search query failed on {coll.name}: {e}")
    return _dedupe_docs(docs)


async def get_search_results(query, limit=5000):
    query = str(query or "").strip()
    if not query:
        recent_limit = min(100, limit)
        results = []
        cursor1 = collection.find({}).sort("_id", -1).limit(recent_limit)
        results.extend(await cursor1.to_list(length=recent_limit))

        if second_collection is not None and len(results) < recent_limit:
            remaining_limit = recent_limit - len(results)
            cursor2 = second_collection.find({}).sort("_id", -1).limit(remaining_limit)
            results.extend(await cursor2.to_list(length=remaining_limit))
        return _dedupe_docs(results)

    try:
        parsed = PTN.parse(query) or {}
    except Exception as e:
        logger.warning(f"PTN parse failed for query '{query}': {e}")
        parsed = {}

    # If the query is a complete filename, PTN strips the extension; keep the
    # raw query as title fallback in case PTN cannot identify a title.
    raw_title = re.sub(
        r"\.(?:mkv|mp4|avi|mov|webm|m4v|flv|wmv|ts|mp3|m4a)$",
        "",
        query,
        flags=re.IGNORECASE
    )
    title = str(parsed.get("title") or raw_title).strip()
    title_pattern = _build_title_pattern(title)
    if not title_pattern:
        return []

    title_cond = {"$regex": title_pattern, "$options": "i"}
    metadata_conditions = _metadata_conditions(parsed)

    # Stage 1: title + parsed metadata (year, season, episode, language, resolution, quality).
    if metadata_conditions:
        strict_filter = {"$and": [_field_or(title_cond)] + [_field_or(c) for c in metadata_conditions]}
        results = await _fetch_docs(strict_filter, limit)
        if results:
            return results

    # Stage 2: title only. Guarantees that a valid title with extra/unparsed tags
    # (or metadata stored only in the caption) still returns files.
    return await _fetch_docs(_field_or(title_cond), limit)


async def delete_files(query):
    query = str(query or "").strip()
    if not query:
        escaped = "."
    else:
        tokens = [re.escape(part) for part in re.split(r"[\s\.\+\-_]+", query) if part]
        escaped = SEP_PATTERN.join(tokens) if tokens else "."

    regex = re.compile(escaped, flags=re.IGNORECASE)
    filter_query = {"file_name": regex}

    result1 = await collection.delete_many(filter_query)
    total_deleted = result1.deleted_count

    if second_collection is not None:
        result2 = await second_collection.delete_many(filter_query)
        total_deleted += result2.deleted_count

    return total_deleted


async def get_file_details(query):
    file_details = await collection.find_one({'_id': query})
    if not file_details and SECOND_FILES_DATABASE_URL and second_collection is not None:
        file_details = await second_collection.find_one({'_id': query})
    return file_details


def encode_file_id(s: bytes) -> str:
    r = b""
    n = 0
    for i in s + bytes([22]) + bytes([4]):
        if i == 0:
            n += 1
        else:
            if n:
                r += b"\x00" + bytes([n])
                n = 0
            r += bytes([i])
    return base64.urlsafe_b64encode(r).decode().rstrip("=")

def unpack_new_file_id(new_file_id):
    decoded = FileId.decode(new_file_id)
    file_id = encode_file_id(
        pack(
            "<iiqq",
            int(decoded.file_type),
            decoded.dc_id,
            decoded.media_id,
            decoded.access_hash
        )
    )
    return file_id

