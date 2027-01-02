"""
种子显式媒体身份匹配回归，防止同名动画与真人版串台。
"""

import pytest

from app.application.torrent.download import TorrentHelper
from app.domain.context import MediaInfo, TorrentInfo
from app.domain.metainfo import MetaInfo
from app.schemas.types import MediaSource, MediaType


@pytest.fixture
def target() -> MediaInfo:
    """
    构造订阅目标，标题与另一部同名作品相同。
    """
    return MediaInfo(
        media_source=MediaSource.TMDB,
        media_id="279923",
        tmdb_id=279923,
        title="醉梦",
        original_title="醉梦",
        names=["Dream"],
        type=MediaType.TV,
        year="2026",
        season_years={1: "2026"},
        seasons={1: [1]},
    )


def test_explicit_tmdb_identity_conflict_rejects_same_title(target):
    """资源显式携带另一部同名作品的 TMDB ID 时，标题相同也不能匹配。"""
    torrent = TorrentInfo(
        title="醉梦 S01E01 1080p WEB-DL {tmdbid=12345}",
        site_name="测试站点",
        category=MediaType.TV.value,
    )

    assert not TorrentHelper.match_torrent(target, MetaInfo(torrent.title), torrent)


def test_explicit_tmdb_identity_match_still_matches(target):
    """资源显式携带目标 TMDB ID 时继续按身份匹配。"""
    torrent = TorrentInfo(
        title="醉梦 S01E01 1080p WEB-DL {tmdbid=279923}",
        site_name="测试站点",
        category=MediaType.TV.value,
    )

    assert TorrentHelper.match_torrent(target, MetaInfo(torrent.title), torrent)


def test_site_declared_identity_conflict_rejects_same_title(target):
    """站点声明的媒体 ID 与目标冲突时，标题相同也不能匹配。"""
    torrent = TorrentInfo(
        title="醉梦 S01E01 1080p WEB-DL",
        site_name="测试站点",
        category=MediaType.TV.value,
        media_source=MediaSource.TMDB,
        media_id="12345",
    )

    assert not TorrentHelper.match_torrent(target, MetaInfo(torrent.title), torrent)


def test_no_explicit_identity_no_year_title_still_matches(target):
    """没有显式身份反证时，无年份同名资源保留既有标题兜底。"""
    torrent = TorrentInfo(
        title="醉梦 S01 1080p WEB-DL",
        site_name="测试站点",
        category=MediaType.TV.value,
    )

    assert TorrentHelper.match_torrent(target, MetaInfo(torrent.title), torrent)
