source 'https://rubygems.org'

# You may use http://rbenv.org/ or https://rvm.io/ to install and use this version
ruby ">= 2.6.10"

# Exclude problematic versions of cocoapods and activesupport that causes build failures.
gem 'cocoapods', '>= 1.13', '!= 1.15.0', '!= 1.15.1'
# activesupport stays on 7.2: GHSA-8474-xrp6-wh69 (safe_constantize slowdown) is fixed only in
# 8.0.5.2 / 8.1.4.1 and cocoapods-core (up to 1.17.0) requires < 8. It is build tooling for
# `pod install` on the Mac and nothing here calls safe_constantize with an outside name;
# tests/test_dependency_guards.py keeps that true and says when the upgrade becomes possible.
gem 'activesupport', '>= 6.1.7.5', '!= 7.1.0'
gem 'xcodeproj', '< 1.29.0'
gem 'concurrent-ruby', '>= 1.3.7'

# Ruby 3.4.0 has removed some libraries from the standard library.
gem 'bigdecimal'
gem 'logger'
gem 'benchmark'
gem 'mutex_m'

# Ruby 4 no longer bundles nkf; CFPropertyList (via CocoaPods) requires it.
gem 'nkf'
