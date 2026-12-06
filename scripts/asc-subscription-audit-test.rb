require "minitest/autorun"
require_relative "asc-subscription-audit"
class CatalogTest < Minitest::Test
  def setup
    @products = %w[basic pro max].product(%w[monthly yearly]).map do |tier, period|
      {"productId" => "com.premiumlivesub.#{tier}.#{period}", "subscriptionPeriod" => period == "monthly" ? "ONE_MONTH" : "ONE_YEAR"}
    end
  end
  def test_valid
    assert validate_catalog(@products)
  end
  def test_missing
    @products.pop
    assert_raises(RuntimeError) { validate_catalog(@products) }
  end
  def test_duplicate
    @products << @products.first.dup
    assert_raises(RuntimeError) { validate_catalog(@products) }
  end
  def test_wrong_period
    @products.first["subscriptionPeriod"] = "ONE_YEAR"
    assert_raises(RuntimeError) { validate_catalog(@products) }
  end
  def test_wrong_id
    @products.first["productId"] = "unrelated"
    assert_raises(RuntimeError) { validate_catalog(@products) }
  end
end
