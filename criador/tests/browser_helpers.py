"""Navigate disclosure controls through the same clicks available to the user."""


def reveal(locator):
    locator.wait_for(state='attached')
    for ancestor in locator.locator('xpath=ancestor::details').all():
        if ancestor.get_attribute('open') is None:
            ancestor.locator(':scope > summary').click()
    return locator


def click(locator):
    reveal(locator).click()
