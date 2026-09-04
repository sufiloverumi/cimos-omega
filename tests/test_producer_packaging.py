import pytest

from cimos_control.producer_packaging import PackagingError, build_packaging
from cimos_control.producer_profiles import resolve_producer_profile


def test_packaging_is_channel_specific_and_nonmisleading():
    p=resolve_producer_profile("DAAS-BUSINESS")
    pkg=build_packaging(profile=p, title="3 AI Data Rules Small Teams Can Enforce #Shorts", description="Three practical controls for small-business AI data handling.", seo_primary_query="small business AI data privacy", thumbnail_promise="3 DATA RULES", hashtags=("#AI","#SmallBusiness","#DataPrivacy"), recent_titles=("How to Automate Invoices #Shorts",), first_frame_matches_content=True)
    assert pkg.title.endswith("#Shorts")
    assert len(pkg.hashtags)<=5
    assert pkg.packaging_style==p.packaging_style


def test_misleading_first_frame_is_blocked():
    p=resolve_producer_profile("DAAS-FACTS")
    with pytest.raises(PackagingError, match="first-frame"):
        build_packaging(profile=p, title="A Strange Ocean Fact #Shorts", description="Educational fact.", seo_primary_query="ocean fact", thumbnail_promise="IMPOSSIBLE OCEAN", hashtags=("#Facts",), recent_titles=(), first_frame_matches_content=False)


def test_repetitive_title_pattern_is_blocked():
    p=resolve_producer_profile("DAAS-TECH")
    with pytest.raises(PackagingError, match="title too similar"):
        build_packaging(profile=p, title="3 AI Settings You Need Today #Shorts", description="Useful settings.", seo_primary_query="AI settings", thumbnail_promise="3 SETTINGS", hashtags=("#AI",), recent_titles=("3 AI Settings You Need Today #Shorts",), first_frame_matches_content=True)


def test_hashtag_stuffing_is_blocked():
    p=resolve_producer_profile("DAAS-LUXURY")
    with pytest.raises(PackagingError, match="hashtags"):
        build_packaging(profile=p, title="Why This Finish Feels Expensive #Shorts", description="Luxury materials explained.", seo_primary_query="luxury material finish", thumbnail_promise="WHY IT FEELS EXPENSIVE", hashtags=("#Luxury","#Design","#Style","#Viral","#FYP","#Trending"), recent_titles=(), first_frame_matches_content=True)
