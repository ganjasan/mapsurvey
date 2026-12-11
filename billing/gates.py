"""Gate helpers: the view decorator and the refusal page.

Both consult `entitlements.for_organization` and nothing else, so a feature
is granted or refused by one rule wherever it is checked.
"""
from functools import wraps

from django.shortcuts import render

from .entitlements import for_organization


def feature_required(request, org, feature_key, status=403):
    """The refusal page: what the feature is and where to get it."""
    return render(request, 'billing/feature_required.html', {
        'org': org, 'feature_key': feature_key, 'entitlements': for_organization(org),
    }, status=status)


def require_feature(feature_key, org_getter):
    """Refuse (403, with an upgrade hint) unless the organisation's plan includes
    the feature.

    `org_getter(request, *args, **kwargs)` returns the organisation the view is
    about; existence and membership checks stay in the view/decorators that
    already do them -- this only decides the plan."""
    def deco(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            org = org_getter(request, *args, **kwargs)
            if not for_organization(org).has(feature_key):
                return feature_required(request, org, feature_key)
            return view(request, *args, **kwargs)
        return wrapper
    return deco
